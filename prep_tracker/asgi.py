"""ASGI config for prep_tracker."""
import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "prep_tracker.settings")
application = get_asgi_application()
