
import pytest
from profile_validator import is_notified


@pytest.mark.parametrize(
    "user, expected",
    [
        # TC01: Notifications enabled
        (
            {
                "id": 1,
                "username": "Nicole",
                "settings": {"notifications": True}
            },
            True
        ),

        # TC02: Settings missing
        (
            {
                "id": 2,
                "username": "Alex"
            },
            False
        ),

        # TC03: Notifications missing
        (
            {
                "id": 3,
                "username": "Mary",
                "settings": {}
            },
            False
        ),

        # TC04: Notifications explicitly disabled
        (
            {
                "id": 4,
                "username": "John",
                "settings": {"notifications": False}
            },
            False
        )
    ]
)
def test_is_notified(user, expected):
    result = is_notified(user)

    assert result is expected

