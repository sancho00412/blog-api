"""Celery app. Start the worker: celery -A settings worker --loglevel=info"""

# Python modules
import os

# Third party modules
from celery import Celery

# Project modules
from settings.conf import ENV_ID

# The same settings module as manage.py: chosen BLOG_ENV_ID.
os.environ.setdefault("DJANGO_SETTINGS_MODULE", f"settings.env.{ENV_ID}")

app = Celery("settings")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()
