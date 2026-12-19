# Crogent for Python

[![SDK tests](https://github.com/Dhanushgunji/crogent-python/actions/workflows/tests.yml/badge.svg)](https://github.com/Dhanushgunji/crogent-python/actions/workflows/tests.yml)
[![License](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
![Python](https://img.shields.io/badge/python-3.9%2B-blue)

Your checkout agent says “Payment received.” Did the money actually go through?

Crogent records what an agent told a customer and checks the result against a database, API or payment provider. This repository contains the Python client, examples and public issue tracker. The verification server and dashboard are private during early access.

[Examples](examples) · [SDK guide](docs/guide.md) · [Report a bug](https://github.com/Dhanushgunji/crogent-python/issues/new/choose) · [Contribute](CONTRIBUTING.md)

## Try it offline

Python 3.9+ and Git are enough to build a check. The SDK has no runtime dependencies.

```sh
git clone https://github.com/Dhanushgunji/crogent-python.git
cd crogent-python
python -m pip install .
python examples/payments.py
```

The example prints payment and refund check definitions. It makes no network requests and moves no money.

## Connect an agent

With early access, set `CROGENT_API_URL` to your HTTPS server and `CROGENT_API_KEY` to your workspace key. Configure the payment provider on the server. Replace the sample payment ID with the ID from the transaction your agent handled.

```python
import os
import crogent

crogent.init(api_url=os.environ["CROGENT_API_URL"],
             api_key=os.environ["CROGENT_API_KEY"], agent="checkout")

run = crogent.track(
    action="collect_payment",
    claim="Your ₹100 payment went through.",
    claimed_success=True,
    checks=[crogent.razorpay_payment("pay_Example", amount=10000, currency="INR")],
)
```

A run ID confirms receipt. Verification happens separately. Use `crogent.get_run(run)` to check the latest result. A missing run ID means delivery was unconfirmed.

| Agent claimed success | Provider reports | Verdict |
| --- | --- | --- |
| ₹100 payment | Captured, matching amount and currency, no refund | Passed |
| ₹100 payment | Failed | Failed |
| ₹100 refund | Processed, matching payment and amount | Passed |
| ₹100 refund | Failed | Failed |
| ₹100 refund | Pending | Pending |
| Either | Credentials rejected | Error |

Razorpay support is for Test Mode. No provider credentials belong in agent payloads. Never retry a charge or refund based only on an inconclusive check.

## Community

Use [Issues](https://github.com/Dhanushgunji/crogent-python/issues) for feedback and feature requests. Replace customer records with fictional examples. See [Security](SECURITY.md) for sensitive reports.

The SDK and examples in this repository are [MIT licensed](LICENSE). Crogent is built by CodeLA.
