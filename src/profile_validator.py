
from typing import Any


def is_notified(user: dict[str, Any]) -> bool:
    """
    Notifications are enabled only when explicitly set to True.
    """
    settings = user.get("settings") or {}
    return settings.get("notifications") is True


users = [
    {
        "id": 1,
        "username": "Nicole",
        "settings": {"notifications": True}
    },
    {
        "id": 2,
        "username": "Alex"
    },
    {
        "id": 3,
        "username": "Mary",
        "settings": {}
    },
    {
        "id": 4,
        "username": "John",
        "settings": None
    },
    {
        "id": 5,
        "username": "Peter",
        "settings": {"notifications": "yes"}
    }
]


if __name__ == "__main__":
    for user in users:
        print(f"{user['username']}: {is_notified(user)}")

