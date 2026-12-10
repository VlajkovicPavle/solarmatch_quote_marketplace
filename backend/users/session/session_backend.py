from django.contrib.auth.backends import BaseBackend

from users.models import User
from users.user_filters import UserFilters
from users.users_service import find_user


class SessionBackend(BaseBackend):
    def get_user(self, user_id: int) -> User | None:
        return find_user(UserFilters.ById(user_id=user_id))
