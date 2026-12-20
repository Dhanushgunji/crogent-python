# SDK guide

Install the CLI and SDK from [PyPI](https://pypi.org/project/crogent/) with Python 3.9 or newer. Run the local demo without a workspace.

```sh
pip install crogent
crogent demo
```

## Connect an agent

For CI checks on local evidence, use [Crogent Verification on GitHub Marketplace](https://github.com/marketplace/actions/crogent-verification). [Read the workflow guide](https://crogent.codela.in/docs/github-action). The steps below cover hosted checks from Python.

Use the client in a server-side agent process. The server owns access to databases, files and providers.

| Helper | What it asks the server to check |
| --- | --- |
| `db_row` | Find a matching row in a configured source |
| `record_matches` | Match fields on one record from an API or a database |
| `file_exists` | Find a file under the configured root |
| `url_ok`, `json_field` | Check a response code or a JSON field |
| `test_passes` | Run a named test configured by the server owner |
| `stripe_payment`, `stripe_refund` | Check a payment or refund through Stripe |
| `razorpay_payment`, `razorpay_refund` | Look up a Razorpay Test Mode transaction |

## Reading results

Call `track` after your agent makes a claim. Use a reference such as an order number instead of personal data. Pass `check_after=10` if the record typically takes ten seconds to appear.

```python
if run is not None:
    result = crogent.get_run(run)
    if result is not None:
        print(result["status"])
```

A passed run means the checks agree with the claim. A failed run means they disagree. Pending means verification is incomplete. Error means a check could not determine the outcome. Unchecked means the agent provided no checks.

Use integer minor units for amounts. $100 USD is 10,000 cents. Link a refund to its original payment ID when available. See [payments.py](../examples/payments.py) and [orders.py](../examples/orders.py).
