"""Inspect two check definitions offline. No credentials or server required."""
import json
import crogent

payment = "pay_Example"
checks = [
    crogent.razorpay_payment(payment, amount=10_000, currency="USD"),
    crogent.razorpay_refund("rfnd_Example", payment_id=payment, amount=10_000, currency="USD"),
]
print(json.dumps(checks, indent=2))
