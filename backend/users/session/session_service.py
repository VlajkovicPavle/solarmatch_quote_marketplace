from django.contrib.auth import login, logout
from django.http import HttpRequest

from users.models import User


def start_session(request: HttpRequest, verified_user: User) -> None:
    login(request, verified_user)


def end_session(request: HttpRequest) -> None:
    logout(request)
