"""
Pytest configuration for Django tests.

Ensures DJANGO_SETTINGS_MODULE is set during collection and switches
the database to SQLite by default to simplify local test runs.

Set USE_POSTGRES_FOR_TESTS=1 to use the Postgres settings from core.settings.
"""
import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "core.settings")

# Configure Django and optionally override DB before tests import REST tools
from django.conf import settings  # noqa: E402

# Prefer fast, dependency-free SQLite during tests unless explicitly requested
if os.environ.get("USE_POSTGRES_FOR_TESTS", "0") != "1":
    settings.DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": ":memory:",
        }
    }

import django  # noqa: E402

django.setup()
