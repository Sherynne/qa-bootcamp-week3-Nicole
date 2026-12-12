
import requests

BASE_URL = "https://api.practicesoftwaretesting.com"


def test_products_status_and_total():
    response = requests.get(
        f"{BASE_URL}/products",
        timeout=10
    )

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data["total"], (int, float))
    assert data["total"] > 0


def test_first_product_has_name_and_price():
    response = requests.get(
        f"{BASE_URL}/products",
        timeout=10
    )

    assert response.status_code == 200

    data = response.json()
    first_product = data["data"][0]

    assert first_product["name"]
    assert first_product["price"] is not None


