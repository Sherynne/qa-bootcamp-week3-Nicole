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
#  Week 3 – QA Engineering & Python Fundamentals

![QA Engineering](https://img.shields.io/badge/Focus-Quality_Assurance-blue)
![Python](https://img.shields.io/badge/Language-Python-3776AB?logo=python&logoColor=white)
![SQL](https://img.shields.io/badge/Database-SQL-orange?logo=postgresql&logoColor=white)
![Status](https://img.shields.io/badge/Status-Completed-success)

##  Overview

This section documents my Week 3 practical exercises, focusing on **data quality validation, Python programming fundamentals, and translating existing TypeScript validation logic into Python**.

The goal was to strengthen my ability to identify data integrity issues, write reusable validation functions, handle missing data, and apply programming concepts to real-world QA scenarios.

---

##  Project Structure

```text
week3/
│
├── sql/
│   └── data-quality.sql
│
├── python_basics/
│   ├── variables_datatypes.py
│   ├── lists_tuples.py
│   ├── dictionaries_sets.py
│   ├── functions.py
│   └── loops.py
│
├── src/
│   └── profile_validator.py
│
└── README.md
```

---

##  1. SQL Data Quality Checks

**File:** `sql/data-quality.sql`

Implemented SQL queries to investigate data integrity and identify inconsistencies in a sample database.

### Validation scenarios

| Rule | Data quality check |
|---|---|
| 01 | Identify orders without matching customers |
| 02 | Detect duplicate customer email addresses |
| 03 | Identify order items with zero or negative quantities |
| 04 | Check for products with negative stock |
| 05 | Find orders without associated order items |

**Key skills:** SQL queries, JOINs, GROUP BY, HAVING, aggregate functions, and data validation.

---

## 2. Python Fundamentals

**Folder:** `python_basics/`

Practised core Python concepts through individual exercises.

| File | Concepts covered |
|---|---|
| `variables_datatypes.py` | Variables and Python data types |
| `lists_tuples.py` | Lists, tuples, indexing and mutability |
| `dictionaries_sets.py` | Key-value pairs, dictionaries and sets |
| `functions.py` | Function definitions, parameters and return values |
| `loops.py` | For loops, while loops, break and continue |

**Key skills:** Python syntax, data structures, iteration, functions and reusable code.

---

##  3. Python Profile Validator

**File:** `src/profile_validator.py`

Reimplemented the Week 2 TypeScript profile validation exercise in Python.

The validator checks whether a user's notifications are enabled while safely handling missing or unexpected settings.

### Test scenarios

| User | Scenario | Expected result |
|---|---|---|
| Nicole | Notifications explicitly set to `True` | `True` |
| Alex | Missing settings | `False` |
| Mary | Settings exist, notifications missing | `False` |
| John | Settings set to `None` | `False` |
| Peter | Notifications contain an unexpected string value | `False` |

### Key implementation

```python
def is_notified(user):
    settings = user.get("settings") or {}
    return settings.get("notifications") is True
```

### Run the validator

```bash
python src/profile_validator.py
```

**Key skills:** Python functions, nested dictionaries, `.get()`, default values, type hints, defensive programming and edge-case handling.

---

##  Key Learning Outcomes

Through these exercises, I strengthened my understanding of:

- Identifying database integrity issues using SQL.
- Working with Python data structures and built-in types.
- Writing reusable functions and applying loops.
- Translating TypeScript logic into Python.
- Handling missing, `None`, and unexpected values.
- Designing validation logic around positive and negative test scenarios.
- Applying defensive programming to improve reliability.

---

##  QA Engineering Connection

These exercises connect programming fundamentals to practical software testing.

As a QA Engineer, understanding SQL helps me investigate backend data, while Python strengthens my ability to build reusable validation logic and eventually develop more advanced automated tests.

**Focus:** Building a stronger foundation in test automation, API testing, database validation, and reliable software quality engineering.

---

