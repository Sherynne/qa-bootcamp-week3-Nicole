import sqlite3
from pathlib import Path

import pytest
import requests

BASE_URL = "https://api.practicesoftwaretesting.com"
HEADERS = {"Accept": "application/json"}

# data/shop.db, found relative to this file so it works from any folder
DB_PATH = Path(__file__).resolve().parent.parent / "data" / "shop.db"


@pytest.fixture
def cart():
    # Setup: create a cart
    response = requests.post(f"{BASE_URL}/carts", headers=HEADERS, timeout=10)
    assert response.status_code in (200, 201), response.text
    cart_id = response.json()["id"]
    print(f"Created cart ID: {cart_id}")

    yield cart_id  # the test runs here

    # Teardown: runs even when the test fails
    requests.delete(f"{BASE_URL}/carts/{cart_id}", headers=HEADERS, timeout=10)
    print(f"Deleted cart ID: {cart_id}")


@pytest.fixture
def product_id():
    response = requests.get(f"{BASE_URL}/products", headers=HEADERS, timeout=10)
    assert response.status_code == 200, response.text
    return response.json()["data"][0]["id"]


@pytest.fixture
def db():
    # mode=ro opens the file read-only, so a test can't change the data
    conn = sqlite3.connect(f"file:{DB_PATH.as_posix()}?mode=ro", uri=True)
    yield conn
    conn.close()  # runs even if the test fails