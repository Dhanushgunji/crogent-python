"""Crogent SDK: record what an AI agent claims it did, so the Crogent server can check it.

Usage:
    import crogent
    crogent.init(api_url="http://127.0.0.1:8000", api_key="dev-key", agent="food-bot")
    crogent.track(
        action="place_order",
        claim="Your order #12 is placed",
        claimed_success=True,
        checks=[crogent.db_row("shop", "orders", {"id": 12})],
    )

The SDK uses only the Python standard library and never raises into your agent:
if the server is down (or anything else goes wrong), it logs a warning and returns None.
"""
from .client import (db_row, file_exists, get_run, score_langfuse, init, json_field, record_matches, stripe_payment, stripe_refund,
                     razorpay_payment, razorpay_refund, test_passes, track, url_ok)

__all__ = ["init", "track", "get_run", "score_langfuse", "db_row", "file_exists", "url_ok", "json_field", "test_passes",
           "razorpay_payment", "razorpay_refund", "stripe_refund", "stripe_payment", "record_matches"]
__version__ = "0.6.0"
