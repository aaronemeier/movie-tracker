from django.contrib.auth.tokens import default_token_generator

from movie_tracker.core.emails import BaseEmailMessage

from . import utils
from .constants import Locations

TEMPLATE_DIRECTORY = "users/email"


class TokenEmail(BaseEmailMessage):
    _url: str | None = None

    def get_context_data(self, **kwargs):
        context = super().get_context_data()

        user = context.get("user")
        context["uid"] = utils.encode_base64(user.pk)
        context["token"] = default_token_generator.make_token(user)
        context["url"] = self._url.format(**context)
        return context


class ActivationEmail(TokenEmail):
    _url = Locations.ACTIVATION_URL
    template_name = f"{TEMPLATE_DIRECTORY}/activation.html"


class ConfirmationEmail(BaseEmailMessage):
    template_name = f"{TEMPLATE_DIRECTORY}/confirmation.html"


class PasswordResetEmail(TokenEmail):
    _url = Locations.PASSWORD_RESET_CONFIRM_URL
    template_name = f"{TEMPLATE_DIRECTORY}/password_reset.html"


class PasswordChangedConfirmationEmail(BaseEmailMessage):
    template_name = f"{TEMPLATE_DIRECTORY}/password_changed_confirmation.html"


class EmailUpdateEmail(TokenEmail):
    _url = Locations.EMAIL_RESET_CONFIRM_URL
    template_name = f"{TEMPLATE_DIRECTORY}/email_update.html"


class EmailChangedConfirmationEmail(BaseEmailMessage):
    template_name = f"{TEMPLATE_DIRECTORY}/email_changed_confirmation.html"


class AccountDeletedEmail(BaseEmailMessage):
    template_name = f"{TEMPLATE_DIRECTORY}/account_deleted_confirmation.html"
