import json
import unittest
from unittest.mock import patch

import crogent


class SDKTests(unittest.TestCase):
    def test_payment(self):
        self.assertEqual(crogent.razorpay_payment("pay_Test", 10000, "INR"),
                         dict(type="razorpay_payment", payment_id="pay_Test", amount=10000, currency="INR"))

    def test_refund(self):
        check = crogent.razorpay_refund("rfnd_Test", "pay_Test")
        self.assertEqual(check, dict(type="razorpay_refund", refund_id="rfnd_Test", payment_id="pay_Test"))

    @patch("urllib.request.urlopen")
    def test_track(self, send):
        send.return_value.__enter__.return_value.read.return_value = b'{"id": 7}'
        crogent.init(api_url="https://example.invalid", api_key="fixture", agent="sample", disabled=False)
        check = crogent.db_row("shop", "orders", {"ref": "test"})
        self.assertEqual(crogent.track("order", "Placed", checks=[check]), 7)
        request = send.call_args.args[0]
        self.assertEqual(request.full_url, "https://example.invalid/api/track")
        self.assertEqual(json.loads(request.data)["checks"], [check])
        self.assertNotIn(b"fixture", request.data)
