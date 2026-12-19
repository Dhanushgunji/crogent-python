import json
import logging
import os
import urllib.error
import urllib.request

log = logging.getLogger("crogent")

_config = {
    "api_url": os.environ.get("CROGENT_API_URL", "http://127.0.0.1:8000"),
    "api_key": os.environ.get("CROGENT_API_KEY", "dev-key"),
    "agent": os.environ.get("CROGENT_AGENT", "my-agent"),
    "timeout": 5.0,
    # CROGENT_DISABLED=1 turns track() into a no-op (for example in your own unit tests).
    "disabled": os.environ.get("CROGENT_DISABLED", "") == "1",
}


def init(api_url=None, api_key=None, agent=None, timeout=None, disabled=None):
    """Set where to send records. Anything left out keeps its current value."""
    if api_url:
        _config["api_url"] = api_url.rstrip("/")
    if api_key:
        _config["api_key"] = api_key
    if agent:
        _config["agent"] = agent
    if timeout:
        _config["timeout"] = timeout
    if disabled is not None:
        _config["disabled"] = bool(disabled)


# --- the ready-made checks -------------------------------------------

def db_row(source, table, where):
    """Pass if `table` in the database named `source` has a row matching `where` (a dict)."""
    return {"type": "db_row", "source": source, "table": table, "where": where}


def file_exists(path):
    """Pass if a file exists at `path` (inside the server's allowed folder)."""
    return {"type": "file_exists", "path": path}


def url_ok(url, expect_status=None):
    """Pass if `url` answers with a 2xx status, or with `expect_status` if you give one."""
    check = {"type": "url_ok", "url": url}
    if expect_status is not None:
        check["expect_status"] = int(expect_status)
    return check


def json_field(url, field, equals=None):
    """Pass if `url` answers 2xx with JSON where `field` (a dotted path like "order.status" or
    "items.0.id") exists, and equals `equals` if you give one.

    Use it to check an order, booking or ticket through your own API, without giving Crogent
    access to your database."""
    check = {"type": "json_field", "url": url, "field": str(field)}
    if equals is not None:
        check["equals"] = equals
    return check


def test_passes(name):
    """Pass if the command the server owner set up under `name` exits with 0 (e.g. a pytest run).
    You only send the name: the real command lives on the server, so nobody can send their own."""
    return {"type": "test_passes", "name": name}


# --- money checks: refunds, payments, orders, bookings ---------------------------

def _drop_none(check):
    return {k: v for k, v in check.items() if v is not None}


def razorpay_payment(payment_id, amount=None, currency=None, order_id=None):
    """Verify a captured Razorpay payment. Use integer minor units (paise for INR)."""
    return _drop_none({"type": "razorpay_payment", "payment_id": payment_id, "amount": amount,
                       "currency": currency, "order_id": order_id})


def razorpay_refund(refund_id, payment_id=None, amount=None, currency=None):
    """Verify a processed Razorpay refund against the original payment."""
    return _drop_none({"type": "razorpay_refund", "refund_id": refund_id, "payment_id": payment_id,
                       "amount": amount, "currency": currency})


def stripe_refund(refund_id=None, payment=None, amount=None, currency=None, customer=None, metadata=None):
    """Pass if Stripe really has this refund, with the right amount / customer / payment, and it didn't fail.

    Give `refund_id` ("re_...") if your agent got one back from Stripe, or `payment` ("pi_..." / "ch_...") to
    find a refund of that payment. `amount` is in the smallest unit: 2000 = 20.00 USD. `metadata` must match
    the refund's Stripe metadata, e.g. {"ticket": "T-881"}.

    A pending refund stays unconfirmed. Crogent looks again later (15 minutes and 1 day after,
    by default) and alerts you if it has failed by then. Stripe's key lives on the Crogent server only."""
    return _drop_none({"type": "stripe_refund", "refund_id": refund_id, "payment": payment, "amount": amount,
                       "currency": currency, "customer": customer, "metadata": metadata})


def stripe_payment(payment_id, amount=None, currency=None, customer=None, metadata=None):
    """Pass if Stripe really took this payment ("pi_..." or "ch_..."): succeeded, right amount and customer,
    and not refunded since. A processing payment stays pending until verification or timeout."""
    return _drop_none({"type": "stripe_payment", "payment_id": payment_id, "amount": amount,
                       "currency": currency, "customer": customer, "metadata": metadata})


def record_matches(fields, url=None, source=None, table=None, key=None, root=None, label=None):
    """Pass if ONE order / booking / return / payment plan exists and every field in `fields` matches.

    Look it up through your own API:   record_matches({"status": "confirmed", "party_size": 4},
                                                      url="https://api.example.com/bookings/B12")
    or in a database the server knows:  record_matches({"total": 20}, source="shop", table="orders",
                                                      key={"ref": "A17"})
    `root` picks a part of the API answer first (e.g. "booking"); `label` names it in alerts ("booking").
    Amounts match whether written as 20, 20.0 or "20.00"."""
    return _drop_none({"type": "record_matches", "fields": fields, "url": url, "source": source, "table": table,
                       "key": key, "root": root, "label": label})


# --- sending ------------------------------------------------------------------

def _to_json(body):
    # default=str: dates, Decimals, UUIDs, Paths... are sent as text instead of crashing.
    return json.dumps(body, default=str).encode()


def track(action, claim, claimed_success=True, checks=None, run_id=None, metadata=None, check_after=0):
    """Send one action and what the agent said about it. Returns the record id, or None.

    check_after: seconds (up to 300) the server waits before checking, for systems that save things
    a moment after they answer.

    Never raises: whatever goes wrong (server down, odd values, a bug in here), your agent keeps running."""
    if _config["disabled"]:
        return None
    try:
        body = {
            "agent": str(_config["agent"]),
            "action": str(action),
            "claim": str(claim),
            "claimed_success": bool(claimed_success),
            "checks": list(checks or []),
            "run_id": None if run_id is None else str(run_id),
            "metadata": dict(metadata or {}),
        }
        if check_after:
            body["check_after"] = max(0.0, min(float(check_after), 300.0))
        req = urllib.request.Request(
            _config["api_url"].rstrip("/") + "/api/track",
            data=_to_json(body),
            headers={"Content-Type": "application/json", "X-Crogent-Key": _config["api_key"]},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=_config["timeout"]) as resp:
            return json.loads(resp.read().decode()).get("id")
    except urllib.error.HTTPError as exc:
        hint = " (check your API key)" if exc.code == 401 else ""
        log.warning("crogent: server refused the record: HTTP %s%s; your agent keeps running", exc.code, hint)
    except Exception as exc:  # noqa: BLE001 - the whole point is to never break the user's agent
        log.warning("crogent: could not send record (%s: %s); your agent keeps running",
                    exc.__class__.__name__, exc)
    return None


def get_run(record_id):
    """Fetch one verification and its history using the configured customer key. Returns None on failure."""
    if _config["disabled"] or type(record_id) is not int or record_id <= 0:
        return None
    try:
        req = urllib.request.Request(
            _config["api_url"].rstrip("/") + f"/api/runs/{record_id}",
            headers={"X-Crogent-Key": _config["api_key"]},
        )
        with urllib.request.urlopen(req, timeout=_config["timeout"]) as resp:
            data = json.loads(resp.read().decode())
            if isinstance(data, dict) and data.get("id") == record_id:
                return data
    except Exception as exc:
        log.warning("crogent: could not fetch verification (%s)", exc.__class__.__name__)
    return None


def score_langfuse(client, record_id, trace_id):
    """Submit only the verdict to a caller-supplied Langfuse client. Caller handles flushing and retries.

    Set run_id=trace_id during track(). Refuse cross-trace updates. Repeat after scheduled checks
    with the same record and trace to update the existing score.
    """
    try:
        if not isinstance(trace_id, str) or not trace_id.strip():
            return False
        run = get_run(record_id)
        if not run or run.get("run_id") != trace_id:
            return False
        status = run["status"]
        if status not in ("passed", "failed", "error", "pending", "unchecked"):
            return False
        client.create_score(trace_id=trace_id, name="crogent.verification", value=status,
                            data_type="CATEGORICAL", score_id=f"crogent-{trace_id}-{record_id}")
        return True
    except Exception as exc:
        log.warning("crogent: could not submit score (%s)", exc.__class__.__name__)
        return False
