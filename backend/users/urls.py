from infrastructure.api_routes import ApiRoutes
from users.users_view import csrf, login, logout, me, register

public_v1 = ApiRoutes.public().versioned("1")
authenticated = ApiRoutes.authenticated()

urlpatterns = [
    public_v1.path("csrf", csrf, name="csrf"),
    public_v1.path("register", register, name="register"),
    public_v1.path("login", login, name="login"),
    authenticated.path("logout/v1", logout, name="logout"),
    authenticated.path("me/v1", me, name="me"),
]
