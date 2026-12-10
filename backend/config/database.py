import json
import os
import sys


def load_database_settings():
    required_postgres_env = {
        name: os.environ.get(name)
        for name in ("POSTGRES_DB", "POSTGRES_USER", "POSTGRES_PASSWORD")
    }
    if not all(required_postgres_env.values()):
        print(
            json.dumps(
                {
                    "level": "ERROR",
                    "event": "database_configuration",
                    "outcome": "failure",
                    "reason": "absent_or_empty_required_environment",
                }
            ),
            file=sys.stderr,
        )
        raise SystemExit(1)

    return {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": required_postgres_env["POSTGRES_DB"],
            "USER": required_postgres_env["POSTGRES_USER"],
            "PASSWORD": required_postgres_env["POSTGRES_PASSWORD"],
            "HOST": os.environ.get("POSTGRES_HOST") or "127.0.0.1",
            "PORT": os.environ.get("POSTGRES_PORT") or "5432",
        },
    }
