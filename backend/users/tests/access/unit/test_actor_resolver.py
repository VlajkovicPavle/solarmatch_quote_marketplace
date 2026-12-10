import pytest

from users.access.actor import Actor, Role
from users.access.actor_resolver import resolve_actor
from users.models import User


@pytest.mark.parametrize(
    ("profile", "expected"),
    [
        ({"homeowner_id": 21}, Actor(Role.HOMEOWNER, 21)),
        ({"installer_id": 34}, Actor(Role.INSTALLER, 34)),
    ],
)
def test_actor_uses_profile_id(profile, expected):
    # Arrange
    user = User(pk=10, **profile)

    # Act
    actor = resolve_actor(user)

    # Assert
    assert actor == expected
