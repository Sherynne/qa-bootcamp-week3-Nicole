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
# QA Automation & Data Quality Testing

A hands-on QA automation project focused on API testing, database validation, Python, and pytest. This project demonstrates how automated tests can validate application behaviour, verify API responses, identify data integrity issues, and ensure test resources are cleaned up properly.

## Project Objectives

- Automate API tests using Python, pytest, and Requests.
- Validate HTTP status codes, response payloads, and expected API behaviour.
- Use pytest fixtures to manage test setup and teardown.
- Interact with a SQLite database using Python's `sqlite3` module.
- Apply SQL queries to identify data integrity and quality issues.
- Analyse test failures and distinguish between product, test, and environment problems.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Test automation and scripting |
| Pytest | Test execution, assertions, and fixtures |
| Requests | HTTP API testing |
| SQLite | Database connectivity and validation |
| SQL | Data quality and integrity checks |
| Postman | Manual API exploration and response validation |
| Git & GitHub | Version control and collaboration |

## Project Structure

```text
week3/
├── data/
│   └── shop.db
├── sql/
│   └── data-quality.sql
├── src/
│   └── profile_validator.py
├── tests/
│   ├── conftest.py
│   ├── test_profile_validator.py
│   ├── test_api.py
│   ├── test_cart.py
│   └── test_shop_data.py
├── pytest.ini
└── README.md
```

## Test Coverage

### 1. Python Unit Testing – Profile Validation

**File:** `tests/test_profile_validator.py`

- Tests notification preference validation.
- Checks expected behaviour for users with enabled, disabled, or missing notification settings.
- Uses assertions and parameterized test cases to validate different inputs.

### 2. API Testing – REST Endpoints

**File:** `tests/test_api.py`

- Sends HTTP requests to the Practice Software Testing API.
- Validates API response status codes and response data.
- Tests expected API behaviour, including successful and unsuccessful requests.
- Uses request timeouts to prevent requests from hanging indefinitely.

### 3. Cart API Testing

**File:** `tests/test_cart.py`

- Creates carts through the API.
- Adds products using valid product IDs and quantities.
- Retrieves cart details to verify that products were added successfully.
- Tests API validation when the required quantity field is missing.
- Verifies expected HTTP responses, including `200` and `422`.

**Fixture implementation:** `tests/conftest.py`

A reusable `cart` fixture handles cart creation and deletion. The fixture uses `yield` to provide the cart ID to tests and execute cleanup afterwards, including when a test fails.

### 4. Database Quality & Integrity Testing

**File:** `tests/test_shop_data.py`

Uses SQL queries from `sql/data-quality.sql` to validate database integrity.

The checks cover:

- **Referential integrity:** Every order must reference an existing customer.
- **Email uniqueness:** No two customers should share an email address.
- **Quantity validation:** Every order item must have a quantity of at least one.
- **Order completeness:** Every order must contain at least one order item.

The `db` fixture in `tests/conftest.py` opens the SQLite database, provides a connection to the tests, and closes it after execution. These tests are read-only and do not modify the database.

## Setup & Installation

Clone the repository:

```bash
git clone <your-repository-url>
cd qa-bootcamp-week3-nicole
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install pytest requests
```

## Running the Tests

Run the complete test suite:

```bash
python -m pytest -v
```

Run individual test files:

```bash
python -m pytest -v tests/test_profile_validator.py
python -m pytest -v tests/test_api.py
python -m pytest -v -s tests/test_cart.py
python -m pytest -v tests/test_shop_data.py
```

Use `-v` for detailed test results and `-s` to display print statements during execution.

## Test Results & Failure Analysis

The API and cart tests validate expected application behaviour, while the database quality tests identify existing data integrity violations.

Some database tests are intentionally expected to fail because the supplied `shop.db` contains records that violate the defined quality rules.

These failures were analysed using the returned database records and classified as product/data problems rather than test or environment problems.

The cart cleanup mechanism was also verified by deliberately failing a test, confirming that the fixture still deleted the cart, and checking that a subsequent GET request returned `404 Not Found`.

## Key QA Concepts Practised

- Test automation with Python and pytest.
- API validation using HTTP methods and status codes.
- Positive and negative testing.
- Test fixtures and resource lifecycle management.
- Setup and teardown using `yield`.
- SQL-based data validation.
- Database referential integrity and uniqueness checks.
- Test failure investigation and root-cause classification.
- Manual API exploration using Postman.
- Version control using Git and GitHub.

---

**Project:** Week 3 QA Automation Bootcamp  
**Focus:** API Testing | Python | Pytest | SQL | Database Testing
