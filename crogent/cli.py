"""Offline verification for local evidence. No credentials or HTTP needed."""
import argparse
import json
import re
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

from . import __version__


def identifier(name):
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name):
        raise ValueError("Use simple SQL identifiers such as order_id")
    return '"' + name + '"'


def matches(db, table, filters):
    terms, values = [], []
    for pair in filters:
        key, sep, value = pair.partition("=")
        if not sep:
            raise ValueError("Use --where column=value")
        # Qualify columns so SQLite cannot interpret an unknown column as a string.
        terms.append("e." + identifier(key) + " = ?")
        values.append(value)
    query = f"SELECT 1 FROM {identifier(table)} AS e WHERE " + " AND ".join(terms) + " LIMIT 1"
    return db.execute(query, values).fetchone() is not None


def demo():
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE TABLE orders (ref TEXT PRIMARY KEY, status TEXT)")
        db.execute("INSERT INTO orders VALUES ('ORD-4120', 'confirmed')")
        results = []
        for state in ("missing", "pending", "confirmed"):
            if state != "missing":
                db.execute("INSERT OR REPLACE INTO orders VALUES ('ORD-4121', ?)", (state,))
            ok = matches(db, "orders", ["ref=ORD-4121", "status=confirmed"])
            results.append(result(ok, "ORD-4121  " + state))
        return results


def result(ok, detail):
    return {"status": "passed" if ok else "failed", "detail": detail}


def unique_object(pairs):
    if len(pairs) != len(dict(pairs)):
        raise ValueError("Ambiguous JSON with duplicate keys")
    return dict(pairs)


def invalid_number(_):
    raise ValueError("Invalid JSON number")


def verify(args):
    path = args.path.resolve()
    if args.command == "file":
        try:
            path.stat()
        except FileNotFoundError:
            return result(False, "File missing")
        return result(path.is_file(), "Regular file required")
    if not path.is_file():
        raise ValueError("Evidence source missing or not a regular file")
    if args.command == "sqlite":
        with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
            db.execute("PRAGMA trusted_schema=OFF")
            db.execute("PRAGMA query_only=ON")
            ok = matches(db, args.table, args.where)
        return result(ok, "Matching row found" if ok else "No matching row")

    options = dict(object_pairs_hook=unique_object, parse_constant=invalid_number)
    expected = json.loads(args.equals, **options) if args.typed else args.equals
    value = json.loads(path.read_text(encoding="utf-8-sig"), **options)
    for key in args.field.split("."):
        if isinstance(value, dict) and key in value:
            value = value[key]
        elif isinstance(value, list) and key.isdecimal() and int(key) < len(value):
            value = value[int(key)]
        else:
            return result(False, "Field missing")
    ok = json.dumps(value, sort_keys=True, allow_nan=False) == json.dumps(
        expected, sort_keys=True, allow_nan=False)
    return result(ok, "Field matches" if ok else "Field mismatch")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="crogent", description="Verify local evidence offline.")
    parser.add_argument("--version", action="version", version="crogent " + __version__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name, help_text in [
        ("demo", "Replay a missing order through confirmation"),
        ("sqlite", "Find a row in a read-only SQLite database"),
        ("json", "Compare a dotted field in a local JSON file"),
        ("file", "Check that a regular file exists"),
    ]:
        cmd = commands.add_parser(name, help=help_text)
        cmd.add_argument("--json", action="store_true", help="Print machine-readable results")
        if name != "demo":
            cmd.add_argument("path", type=Path)
        if name == "sqlite":
            cmd.add_argument("--table", required=True)
            cmd.add_argument("--where", action="append", required=True, metavar="COLUMN=VALUE")
        if name == "json":
            cmd.add_argument("--field", required=True, help="Example: payments.0.status")
            cmd.add_argument("--equals", required=True)
            cmd.add_argument("--typed", action="store_true", help="Parse expected value as JSON")
    args = parser.parse_args(argv)
    try:
        if args.command == "demo":
            rows = demo()
            code = 0 if [r["status"] for r in rows] == ["failed", "failed", "passed"] else 2
        else:
            rows = [verify(args)]
            code = 0 if rows[0]["status"] == "passed" else 1
    except (ValueError, OSError, sqlite3.Error, RecursionError, RuntimeError) as exc:
        message = str(exc) if type(exc) is ValueError else "Check source, format and permissions"
        if isinstance(exc, sqlite3.Error):
            message = "Check database, table and column names"
        rows, code = [{"status": "error", "detail": message}], 2
    if args.json:
        print(json.dumps(rows))
    else:
        for row in rows:
            print(f"{row['status'].upper():6}  {row['detail']}", file=sys.stderr if code == 2 else sys.stdout)
    return code
