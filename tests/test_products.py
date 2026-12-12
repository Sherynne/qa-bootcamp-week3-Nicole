import requests

response = requests.get(
    "https://api.practicesoftwaretesting.com/products",
    timeout=10
)

print(response.status_code)
print(response.json()["total"])
