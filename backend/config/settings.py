import os

from config.database import load_database_settings
from config.middleware import MIDDLEWARE as MIDDLEWARE

# --- Core settings ---
DEBUG = True
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY")
ROOT_URLCONF = "config.urls"

# --- Database ---
DATABASES = load_database_settings()

# --- Applications ---
INSTALLED_APPS = [
    "django.contrib.contenttypes",
    "django.contrib.auth",
    "django.contrib.sessions",
    "users",
    "marketplace",
]

# --- Authentication ---
AUTH_USER_MODEL = "users.User"
AUTHENTICATION_BACKENDS = ["users.session.session_backend.SessionBackend"]

# --- Sessions ---
SESSION_COOKIE_AGE = 2 * 60 * 60
SESSION_SAVE_EVERY_REQUEST = True

# --- Logging ---
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {
        "http_errors": {"class": "logging.StreamHandler"},
    },
    "loggers": {
        "solarmatch.http_errors": {
            "handlers": ["http_errors"],
            "level": "INFO",
            "propagate": False,
        },
    },
}
