

from profile_validator import is_notified


# TC01: Notifications are enabled
def test_notifications_enabled():
    user = {
        "id": 1,
        "username": "Nicole",
        "settings": {"notifications": True}
    }

    assert is_notified(user) is True


# TC02: User settings are missing
def test_settings_missing():
    user = {
        "id": 2,
        "username": "Alex"
    }

    assert is_notified(user) is False


# TC03: Notifications key is missing
def test_notifications_missing():
    user = {
        "id": 3,
        "username": "Mary",
        "settings": {}
    }

    assert is_notified(user) is False


# TC04: Notifications are explicitly disabled
def test_notifications_disabled():
    user = {
        "id": 4,
        "username": "John",
        "settings": {"notifications": False}
    }

    assert is_notified(user) is False
