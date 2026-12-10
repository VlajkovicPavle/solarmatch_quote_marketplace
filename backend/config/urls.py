from django.urls import include, path

from infrastructure.views.health import health
from users.users_view import csrf, login, logout, me, register

public_patterns = [
    path("health", health, name="health"),
    path("csrf", csrf, name="csrf"),
    path("register", register, name="register"),
    path("login", login, name="login"),
]

api_patterns = [
    path("public/v1/", include(public_patterns)),
    path("logout/v1", logout, name="logout"),
    path("me/v1", me, name="me"),
]

urlpatterns = [
    path("api/", include(api_patterns)),
]
