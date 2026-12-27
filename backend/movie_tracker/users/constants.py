from urllib.parse import urljoin

from django.conf import settings


class Locations:
    ACTIVATION_URL = urljoin(settings.APP_FRONTEND_URL, "/activate-account/{uid}/{token}")
    PASSWORD_RESET_CONFIRM_URL = urljoin(settings.APP_FRONTEND_URL, "/reset-password/{uid}/{token}")
    EMAIL_RESET_CONFIRM_URL = urljoin(settings.APP_FRONTEND_URL, "/settings/email/{uid}/{token}/{new_email}")
