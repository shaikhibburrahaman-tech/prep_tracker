"""
Django settings for prep_tracker.
Secrets and the DEBUG flag are read from environment variables.
"""
import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------
# SECURITY: read from environment variables
# ---------------------------------------------------------------
# DEBUG defaults to True so local development "just works".
# On the server we set DEBUG=False (see README / WSGI file).
DEBUG = os.environ.get("DEBUG", "True").lower() == "true"

SECRET_KEY = os.environ.get("SECRET_KEY")
if not SECRET_KEY:
    if DEBUG:
        # Only used locally. Never use this key in production.
        SECRET_KEY = "django-insecure-local-dev-key-change-me"
    else:
        raise ImproperlyConfigured("Set the SECRET_KEY environment variable.")

# Comma-separated list, e.g. "yourusername.pythonanywhere.com"
ALLOWED_HOSTS = os.environ.get(
    "ALLOWED_HOSTS", "localhost,127.0.0.1,.pythonanywhere.com"
).split(",")

# ---------------------------------------------------------------
# Applications
# ---------------------------------------------------------------
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "tracker",  # our app
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",  # CSRF protection
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "prep_tracker.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],  # project-level templates folder
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "prep_tracker.wsgi.application"

# ---------------------------------------------------------------
# Database: SQLite (simple, no setup needed)
# ---------------------------------------------------------------
import os
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.mysql",
        'NAME':os.environ.get('DB_NAME','prep_tracker'),
        'USER': os.environ.get('DB_USER','root'),
        'PASSWORD': os.environ.get('DB_PASSWORD','HIBBUR'),
        'HOST': os.environ.get('DB_HOST','localhost'),
        'PORT': os.environ.get('DB_PORT','3306'),
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# ---------------------------------------------------------------
# Internationalization
# ---------------------------------------------------------------
LANGUAGE_CODE = "en-us"
# "Today" is decided using this time zone, so the day changes at
# midnight India time (important for the daily tracker!).
TIME_ZONE = "Asia/Kolkata"
USE_I18N = True
USE_TZ = True

# ---------------------------------------------------------------
# Static files (CSS)
# ---------------------------------------------------------------
STATIC_URL = " /static/"
STATICFILES_DIRS = [BASE_DIR / "static"]   # where we keep our own CSS
STATIC_ROOT = BASE_DIR / "staticfiles"     # where collectstatic copies files

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ---------------------------------------------------------------
# Production-only security settings
# ---------------------------------------------------------------
if not DEBUG:
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
