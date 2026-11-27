"""Local development settings."""

# Project modules
from settings.base import *  # noqa: F403

DEBUG = True

ALLOWED_HOSTS: list[str] = ["localhost", "127.0.0.1"]

# Emails are only printed to the terminal .
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",  # noqa: F405
    },
}
