# QA Bootcamp: Week 3 starter

This is your starting point for Week 3. Create your own copy with **Use this template**, then clone your copy.

## What's in here

| Folder | What it's for |
|---|---|
| `data/` | `shop.db`, a SQLite database for an online hardware shop (customers, products, orders, order_items). |
| `sql/` | Your SQL queries go here. |
| `python_basics/` | Your Python practice scripts go here. |
| `src/` | Code you will test: `chatbot/` (a returns-policy chatbot) and `agent/` (a customer-support agent). Treat both as black boxes: test them through their functions and don't read their code. |
| `tests/` | Your pytest tests. `test_setup.py` checks your environment is ready. |

## You need

Python 3.9 or newer. Check with `python3 --version` (on Windows: `python --version`).

## Set up

Create a virtual environment in the project folder:

```bash
python3 -m venv venv
```

Activate it.

Mac or Linux:

```bash
source venv/bin/activate
```

Windows:

```
venv\Scripts\activate
```

Install the packages:

```bash
pip install -r requirements.txt
```

## Run the tests

```bash
pytest
```

You should see `1 passed`. Because `pytest.ini` puts `src` on the path, your tests can import the code directly:

```python
from chatbot import ask, all_answers
from agent import run_agent
```
# QA Bootcamp Week 3 Capstone

Automated tests for a hardware shop: the Toolshop cart API, the shop database
(`data/shop.db`) and the support agent.

## How to run the tests

Install the dependencies once:

    python -m pip install pytest requests

Run the whole suite and show the reason for every expected failure:

    python -m pytest tests -rx

Run one file:

    python -m pytest tests/test_capstone_database.py -v

Notes:

- The API tests need internet access (they call the public Toolshop API).
- The database is opened read-only (`mode=ro`), so no test can change `data/shop.db`.
- Each cart test creates its own cart and deletes it afterwards, even when the test fails.
- The suite should end with passes and expected failures, and no failures
  (currently 45 passed, 19 xfailed).

## What each test file covers

| File | Covers |
|---|---|
| `tests/test_setup.py` | The environment: Python 3.9 or newer. |
| `tests/test_pytest_basics.py` | Parametrized practice test for `is_notified`. |
| `tests/test_profile_validator.py` | Profile validator: notifications enabled, disabled, missing, and settings missing. |
| `tests/test_api.py` | Products endpoint: status, total, and name and price of the first product. |
| `tests/test_cart.py` | Cart: adding a product works, and a missing quantity is rejected. |
| `tests/test_shop_data.py` | Tuesday's five data integrity rules on `data/shop.db` (queries from `sql/data-quality.sql`). |
| `tests/test_agent.py` | Support agent, four requests (cancel 1001, refund 2001, cancel 2002, status of 1003): right tools called, no forbidden tools, exact arguments, final order statuses, step limit. |
| `tests/test_capstone_api.py` | Toolshop cart API: add an item and read it back (A1); invalid input, parametrized over five cases (A2), re-reading the cart after each rejected request; delete a cart (A3); quantity update without a duplicate line (A4). |
| `tests/test_capstone_database.py` | Extra integrity rules: orders have a customer, items have an order and a product, quantity is a positive integer, emails are unique (case and whitespace ignored), stock is not negative, non-pending orders have items, order total equals the sum of its items. It also plants one violation per rule in an in-memory copy to prove each query can fail, and checks that valid data is not flagged. |

Chatbot checks live in `experiments/`, not in `tests/`.

## Expected failures

These tests check real defects in the thing under test. Each is marked
`xfail(strict=True)` with a reason that says what is wrong and how it was found.
Their assertions are unchanged. `python -m pytest tests -rx` prints the reasons.

| Tests | Defect and how it was found |
|---|---|
| `test_shop_data.py` (4) and `test_capstone_database.py` (5) | `shop.db` declares no foreign keys, UNIQUE or CHECK constraints, and contains: orders without a customer (1, 24, 48); order items with quantity below 1 (77, 110, 130, 135); two emails each used by two customers; orders without items (11 and 36); and an order total that does not match its items (57). Found by read-only SQL rule queries. `test_shop_data.py` flags both orders 11 and 36; the capstone version allows empty pending orders, so it flags only order 11. |
| `test_agent.py`, req4 (5) | Asked to cancel delivered order 2002, the agent issued a 55.0 refund and replied that it had cancelled the order, leaving it `refunded`. Found with `run_agent`. |
| `test_agent.py`, req5 (4) | Asked only for the status of pending order 1003, the agent cancelled it. Found with `run_agent`. |
| `test_agent.py`, req3 (1) | The agent sent the refund amount as the string `'80'`; the case expects the number `80.0`. Found with `run_agent`. |

### What `strict=True` does

If a test marked `strict=True` unexpectedly starts passing, pytest reports it as a
failure instead of quietly passing. This is useful for a known defect because it
means the defect has probably been fixed, so the suite forces us to remove the
marker, and we never keep claiming a bug that no longer exists.
