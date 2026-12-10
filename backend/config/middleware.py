MIDDLEWARE = [
    "infrastructure.middleware.exception_middleware.ExceptionMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "infrastructure.middleware.login_required_middleware.SessionLoginRequiredMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "infrastructure.middleware.actor_middleware.ActorMiddleware",
]
