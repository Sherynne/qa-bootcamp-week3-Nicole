"""Capstone Area A: Toolshop cart API.

Source of every expected value: the Toolshop API documentation (Swagger UI at
https://api.practicesoftwaretesting.com/api/documentation).

!! BEFORE SUBMITTING: open the Swagger UI and check every value in the DOCS block below.
!! I could not read the spec programmatically, so these are UNVERIFIED. Correct them from the
!! documentation, never from what the live API returns. If the API disagrees with the docs,
!! that is the defect you report; do not edit the expectation to make the test pass.

Each test uses the `cart` fixture (own cart, deleted in teardown) and `product_id`
(looked up at runtime), so tests are independent.
"""
import pytest
import requests

BASE_URL = "https://api.practicesoftwaretesting.com"
HEADERS = {"Accept": "application/json"}

# ---- DOCS: expected values, to be verified against Swagger ------------------------
DOCS = {
    "add_item_ok": 200,         # POST /carts/{id}  body {product_id, quantity}   VERIFY
    "update_qty_ok": 200,       # PUT  /carts/{id}/product/quantity               VERIFY
    "delete_cart_ok": 204,      # DELETE /carts/{id}                              VERIFY
    "get_deleted_cart": 404,    # GET /carts/{id} after delete                    VERIFY
}
# A2 rows: (case id, payload builder, documented status).  VERIFY each status.
INVALID_ITEMS = [
    ("quantity_zero",      lambda pid: {"product_id": pid, "quantity": 0},        422),
    ("quantity_negative",  lambda pid: {"product_id": pid, "quantity": -1},       422),
    ("quantity_not_number", lambda pid: {"product_id": pid, "quantity": "abc"},   422),
    ("missing_product_id", lambda pid: {"quantity": 1},                           422),
    # Was 404 (my recollection). Changed to 422 as a validation error on product_id.
    # VERIFY in Swagger (POST /carts/{id} responses): if the docs say 404, set it back and
    # keep the failing test, because that would be a real API defect.
    ("unknown_product_id", lambda pid: {"product_id": "does-not-exist", "quantity": 1}, 422),
]


# ---- helpers ----------------------------------------------------------------------
def add_item(cart_id, payload):
    return requests.post(f"{BASE_URL}/carts/{cart_id}", json=payload,
                         headers=HEADERS, timeout=10)


def get_cart(cart_id):
    return requests.get(f"{BASE_URL}/carts/{cart_id}", headers=HEADERS, timeout=10)


def cart_lines(cart_id):
    """Returns the cart's line items. Field name `cart_items`: VERIFY in the docs."""
    response = get_cart(cart_id)
    assert response.status_code == 200, f"setup/readback failed: {response.text}"
    return response.json()["cart_items"]


# ---- A1: create, add, read back ---------------------------------------------------
def test_capstone_a1_added_product_is_stored_with_quantity(cart, product_id):
    """Catches an API that loses the item, stores the wrong product, or stores the
    wrong quantity."""
    response = add_item(cart, {"product_id": product_id, "quantity": 2})
    assert response.status_code == DOCS["add_item_ok"], response.text

    lines = cart_lines(cart)
    assert len(lines) == 1, f"expected exactly one line, got {lines}"
    assert lines[0]["product_id"] == product_id
    assert lines[0]["quantity"] == 2


# ---- A2: invalid input, parametrized ----------------------------------------------
@pytest.mark.parametrize(
    "build_payload, expected_status",
    [pytest.param(build, status, id=case) for case, build, status in INVALID_ITEMS],
)
def test_capstone_a2_invalid_item_is_rejected_and_cart_unchanged(
        cart, product_id, build_payload, expected_status):
    """Catches an API that accepts invalid input, returns the wrong status, or
    returns an error but still modifies the cart."""
    response = add_item(cart, build_payload(product_id))
    assert response.status_code == expected_status, response.text
    assert cart_lines(cart) == [], "rejected request must not add anything to the cart"


# ---- A3: delete -------------------------------------------------------------------
def test_capstone_a3_deleted_cart_is_no_longer_retrievable(cart):
    """Catches a delete that reports success but leaves the cart accessible."""
    deleted = requests.delete(f"{BASE_URL}/carts/{cart}", headers=HEADERS, timeout=10)
    assert deleted.status_code == DOCS["delete_cart_ok"], deleted.text

    assert get_cart(cart).status_code == DOCS["get_deleted_cart"]


# ---- A4: quantity update ----------------------------------------------------------
def test_capstone_a4_update_replaces_quantity_without_duplicate_line(cart, product_id):
    """Catches an update that is ignored, ADDS to the old quantity (1 + 5 = 6), or
    creates a second line for the same product."""
    assert add_item(cart, {"product_id": product_id, "quantity": 1}).status_code == \
        DOCS["add_item_ok"]

    response = requests.put(f"{BASE_URL}/carts/{cart}/product/quantity",
                            json={"product_id": product_id, "quantity": 5},
                            headers=HEADERS, timeout=10)
    assert response.status_code == DOCS["update_qty_ok"], response.text

    lines = cart_lines(cart)
    assert len(lines) == 1, f"duplicate line created: {lines}"
    assert lines[0]["quantity"] == 5