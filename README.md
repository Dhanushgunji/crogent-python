<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset=".github/assets/crogent-logo-on-dark.svg">
    <img src=".github/assets/crogent-logo.svg" width="192" alt="Crogent">
  </picture>
</p>

<h1 align="center">Crogent Python SDK</h1>

<p align="center">Check whether an agent’s actions match what it told the customer.</p>

<p align="center">
  <a href="https://github.com/Dhanushgunji/crogent-python/actions/workflows/tests.yml"><img alt="SDK tests" src="https://github.com/Dhanushgunji/crogent-python/actions/workflows/tests.yml/badge.svg"></a>
  <img alt="Python 3.9+" src="https://img.shields.io/badge/Python-3.9%2B-3776AB">
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-22863a"></a>
</p>

<p align="center">
  <a href="https://github.com/Dhanushgunji/crogent">Crogent</a> ·
  <a href="https://crogent.codela.in/demo">Live demo</a> &middot;
  <a href="https://github.com/Dhanushgunji/crogent-examples">Examples</a> &middot;
  <a href="#quickstart">Quickstart</a> ·
  <a href="https://github.com/Dhanushgunji/crogent/blob/main/docs/integrations.md">Integrations</a> ·
  <a href="docs/guide.md">Reference</a> ·
  <a href="https://github.com/Dhanushgunji/crogent-python/issues">Issues</a> ·
  <a href="CONTRIBUTING.md">Contributing</a>
</p>

An agent says **“Your $100 payment went through.”** Crogent checks the transaction with the provider and records whether the evidence supports that message.

## Installation

Install the SDK from GitHub with Python 3.9+ and Git. It has no third-party runtime dependencies.

```sh
python -m pip install git+https://github.com/Dhanushgunji/crogent-python.git
```

## Quickstart

Build a check locally. This step requires no account or payment credentials.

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

Clone this repository to run the [examples](examples) from its root.

```sh
git clone https://github.com/Dhanushgunji/crogent-python.git
cd crogent-python
python -m pip install .
python examples/payments.py
python examples/orders.py
```

| Use case | Start here |
| --- | --- |
| Verify payments and refunds | [Payment checks](examples/payments.py) |
| Check an order in a database | [Order checks](examples/orders.py) |
| Query an API, run a named test or inspect a file | [SDK reference](docs/guide.md) |

## Community

[Request a feature or report a bug](https://github.com/Dhanushgunji/crogent-python/issues/new/choose) using fictional data. [Report security issues privately](SECURITY.md).

The [MIT license](LICENSE) covers this SDK and its examples. The verification server and dashboard source remain private during early access.

Built by CodeLA. ❤️
