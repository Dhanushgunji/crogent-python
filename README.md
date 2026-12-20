<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Dhanushgunji/crogent-python/main/.github/assets/crogent-logo-on-dark.svg">
    <img src="https://raw.githubusercontent.com/Dhanushgunji/crogent-python/main/.github/assets/crogent-logo.svg" width="192" alt="Crogent">
  </picture>
</p>

<h1 align="center">Crogent CLI &amp; Python SDK</h1>

<p align="center">Check whether an agent’s actions match what it told the customer.</p>

<p align="center">
  <a href="https://github.com/Dhanushgunji/crogent-python/actions/workflows/tests.yml"><img alt="SDK tests" src="https://github.com/Dhanushgunji/crogent-python/actions/workflows/tests.yml/badge.svg"></a>
  <a href="https://pypi.org/project/crogent/"><img alt="Crogent on PyPI" src="https://img.shields.io/pypi/v/crogent.svg"></a>
  <a href="https://github.com/marketplace/actions/crogent-verification"><img alt="Crogent Verification on GitHub Marketplace" src="https://img.shields.io/github/v/release/Dhanushgunji/crogent.svg?label=GitHub%20Marketplace&amp;logo=github&amp;color=24292f"></a>
  <img alt="Python 3.9+" src="https://img.shields.io/badge/Python-3.9%2B-3776AB">
  <a href="https://github.com/Dhanushgunji/crogent-python/blob/main/LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-22863a"></a>
</p>

<p align="center">
  <a href="https://github.com/Dhanushgunji/crogent">Crogent</a> ·
  <a href="https://crogent.codela.in/demo">Live demo</a> &middot;
  <a href="https://github.com/Dhanushgunji/crogent-examples">Examples</a> &middot;
  <a href="#quickstart">Quickstart</a> ·
  <a href="https://github.com/Dhanushgunji/crogent/blob/main/docs/integrations.md">Integrations</a> ·
  <a href="https://github.com/Dhanushgunji/crogent-python/blob/main/docs/guide.md">Reference</a> ·
  <a href="https://github.com/Dhanushgunji/crogent-python/issues">Issues</a> ·
  <a href="https://github.com/Dhanushgunji/crogent-python/blob/main/CONTRIBUTING.md">Contributing</a>
</p>

An agent says **“Your order is confirmed.”** Check the order in SQLite, inspect a saved JSON response or look for a receipt. Local checks need no account, credentials or network connection.

## Installation

Use Python 3.9+ in a virtual environment. The CLI and SDK ship together with no third-party runtime dependencies. Install both from [PyPI](https://pypi.org/project/crogent/).

```sh
pip install crogent
```

## Quickstart

```sh
crogent demo
```

```text
FAILED  ORD-4121  missing
FAILED  ORD-4121  pending
PASSED  ORD-4121  confirmed
```

The demo checks the same claim three times in a temporary in-memory database. It exits successfully when all three results match the expected sequence. If the command is outside your PATH, use `python -m crogent demo`.

### Check your own evidence

Replace the example paths with your files. Run from a trusted directory and use trusted local data.

```sh
crogent sqlite shop.db --table orders --where ref=ORD-4121 --where status=confirmed
crogent json payment.json --field payment.status --equals captured
crogent json payment.json --field payment.amount --equals 10000 --typed --json
crogent file receipts/ORD-4121.pdf
```

- SQLite opens an existing database read-only. All conditions must match one row. Use simple identifiers and repeat `--where` for each equality.
- JSON supports dotted keys and zero-based array positions like `items.0.status`. Values are strings unless `--typed` parses the expected value as JSON. A saved response only proves what was in that file.
- File checks follow symlinks and verify regular-file existence only.
- Use exit code **0** for a match, **1** for a mismatch and **2** for a usage or source error. Add `--json` for a list of results with `status` and `detail`. Argument errors print usage to stderr.

### GitHub Actions

Use [Dhanushgunji/crogent@v1.0.1](https://github.com/marketplace/actions/crogent-verification) to run CLI checks before a deployment. The action installs its own pinned CLI and reports a mismatch separately from an unavailable source. [Copy a working workflow](https://github.com/Dhanushgunji/crogent-examples/blob/main/.github/workflows/verify-order.yml).

### Build a hosted check in Python

Create a check definition without sending it.

```python
import crogent

payment = crogent.razorpay_payment("pay_Example", amount=10_000, currency="USD")
print(payment)
```

The SDK represents $100 USD as 10,000 cents. The example creates a check definition and makes no network request.

### Connect your agent

If you have early access, set `CROGENT_API_URL` to your HTTPS server and `CROGENT_API_KEY` to your workspace key. Configure provider credentials on the server. For this example, use a Razorpay Test Mode payment denominated in USD.

```python
import os
import crogent

crogent.init(
    api_url=os.environ["CROGENT_API_URL"],
    api_key=os.environ["CROGENT_API_KEY"],
    agent="checkout",
)

run_id = crogent.track(
    action="collect_payment",
    claim="Your $100 payment went through.",
    claimed_success=True,
    checks=[crogent.razorpay_payment(
        os.environ["TEST_PAYMENT_ID"], amount=10_000, currency="USD"
    )],
)
```

A run ID confirms receipt. Verification happens separately. Use `crogent.get_run(run_id)` to read the latest verdict. If delivery is unconfirmed, `track` returns `None`.

## Reading the verdict

| Agent claimed success | Provider reports | Verdict |
| --- | --- | --- |
| $100 payment | Captured for $100 USD, no refunds | **Passed** |
| $100 payment | Failed | **Failed** |
| $100 refund | Processed for $100 USD against the original payment | **Passed** |
| $100 refund | Failed | **Failed** |
| $100 refund | Pending | **Pending** |
| Either | Credentials rejected | **Error** |

Never retry a payment or refund based only on an inconclusive check.

## Try it offline

Want to see a check fail and then pass? [Run the missing-order walkthrough](https://github.com/Dhanushgunji/crogent-examples#try-it-locally) with an in-memory SQLite database. You can also compare Stripe and Razorpay outcomes using fictional records. You can [explore the live demo](https://crogent.codela.in/demo) in your browser.

Clone this repository to run the [examples](https://github.com/Dhanushgunji/crogent-python/tree/main/examples) from its root.

```sh
git clone https://github.com/Dhanushgunji/crogent-python.git
cd crogent-python
pip install crogent
python examples/payments.py
python examples/orders.py
```

| Use case | Start here |
| --- | --- |
| Verify payments and refunds | [Payment checks](https://github.com/Dhanushgunji/crogent-python/blob/main/examples/payments.py) |
| Check an order in a database | [Order checks](https://github.com/Dhanushgunji/crogent-python/blob/main/examples/orders.py) |
| Query an API, run a named test or inspect a file | [SDK reference](https://github.com/Dhanushgunji/crogent-python/blob/main/docs/guide.md) |

## Community

[Request a feature or report a bug](https://github.com/Dhanushgunji/crogent-python/issues/new/choose) using fictional data. [Report security issues privately](https://github.com/Dhanushgunji/crogent-python/blob/main/SECURITY.md).

The [MIT license](https://github.com/Dhanushgunji/crogent-python/blob/main/LICENSE) covers this SDK and its examples. The verification server and dashboard source remain private during early access.

Built by CodeLA. ❤️
