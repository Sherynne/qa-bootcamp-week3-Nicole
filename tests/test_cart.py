import requests
from conftest import BASE_URL, HEADERS


def test_adding_product_to_cart_works(cart, product_id):
    print(f"cart id: {cart}, product id: {product_id}")

    add = requests.post(
        f"{BASE_URL}/carts/{cart}",
        json={"product_id": product_id, "quantity": 2},
        headers=HEADERS,
        timeout=10,
    )
    assert add.status_code == 200, add.text

    got = requests.get(f"{BASE_URL}/carts/{cart}", headers=HEADERS, timeout=10)
    assert got.status_code == 200, got.text
    items = got.json()["cart_items"]
    assert any(item["product"]["id"] == product_id for item in items), got.text


def test_missing_quantity_is_rejected(cart, product_id):
    print(f"cart id: {cart}, product id: {product_id}")

    response = requests.post(
        f"{BASE_URL}/carts/{cart}",
        json={"product_id": product_id},  # quantity left out on purpose
        headers=HEADERS,
        timeout=10,
    )
    assert response.status_code == 422, response.text
    assert "quantity" in response.text.lower(), response.text