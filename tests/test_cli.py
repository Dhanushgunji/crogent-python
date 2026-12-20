import io
import json
import sqlite3
import tempfile
import unittest
from contextlib import closing, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from crogent.cli import main


class LocalChecks(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "my # evidence"

    def check(self, code, *args):
        with redirect_stdout(io.StringIO()) as output, patch("urllib.request.urlopen") as send:
            self.assertEqual(main([*args, "--json"]), code)
            send.assert_not_called()
        rows = json.loads(output.getvalue())
        self.assertEqual(rows[-1]["status"], ("passed", "failed", "error")[code])
        return rows

    def test_demo(self):
        self.assertEqual([r["status"] for r in self.check(0, "demo")],
                         ["failed", "failed", "passed"])

    def test_files(self):
        self.check(1, "file", str(self.path))
        self.check(1, "file", str(self.path.parent))
        self.path.touch()
        self.check(0, "file", str(self.path))

    def test_database(self):
        args = ["sqlite", str(self.path), "--table", "orders", "--where", "ref=A", "--where"]
        self.check(2, *args, "status=confirmed")
        self.assertFalse(self.path.exists())
        with closing(sqlite3.connect(self.path)) as db:
            db.execute("CREATE TABLE orders (ref TEXT, status TEXT)")
            db.execute("INSERT INTO orders VALUES ('A','pending'), ('B','confirmed')")
            db.commit()
        before = self.path.read_bytes()
        self.check(0, *args, "status=pending")
        self.check(1, *args, "status=confirmed")
        self.check(1, *args, "status=' OR 1=1 --")
        for invalid in ["nosuch=nosuch", "bad key=x", "bad"]:
            self.check(2, *args, invalid)
        self.assertEqual(before, self.path.read_bytes())

    def test_json(self):
        args = ["json", str(self.path), "--field", "items.0.value", "--equals"]
        self.path.write_text('{"items":[{"value":1}]}')
        self.check(0, *args, "1", "--typed")
        self.check(1, *args, "1")
        self.check(1, *args, "true", "--typed")
        self.path.write_text('{"items":[]}')
        self.check(1, *args, "null", "--typed")
        for invalid in ["{", '{"a":1,"a":2}', "NaN"]:
            self.path.write_text(invalid)
            self.check(2, *args, "1")
