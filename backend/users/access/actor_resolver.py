from django.contrib.auth.models import AnonymousUser

from users.access.actor import Actor, Role
from users.models import User


def resolve_actor(user: User | AnonymousUser) -> Actor | None:
    if not user.is_authenticated:
        return None
    homeowner_id = user.homeowner_id
    installer_id = user.installer_id
    if homeowner_id is not None and installer_id is None:
        return Actor(Role.HOMEOWNER, homeowner_id)
    if installer_id is not None and homeowner_id is None:
        return Actor(Role.INSTALLER, installer_id)
    raise ValueError("An authenticated user must have exactly one profile.")
