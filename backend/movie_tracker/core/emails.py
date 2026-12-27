from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.mail import EmailMultiAlternatives
from django.db.models import Model
from django.template.context import make_context
from django.template.loader import get_template
from django.utils import translation
from django.views.generic.base import ContextMixin

from movie_tracker.users.models import User as UserModel

User: type[UserModel | Model] = get_user_model()


class BaseEmailMessage(EmailMultiAlternatives, ContextMixin):
    _node_map = {
        "subject": "subject",
        "text_body": "body",
        "html_body": "html",
    }
    template_name: str | None = None

    def __init__(self, request=None, context=None, template_name=None, **kwargs):
        super().__init__(**kwargs)

        self.request = request
        self.context = {} if context is None else context
        self.html = None

        if template_name is not None:
            self.template_name = template_name

    def get_context_data(self, **kwargs) -> dict:
        ctx = super().get_context_data(**kwargs)
        context = dict(ctx, **self.context)
        user: UserModel | None
        if self.request:
            protocol = context.get("protocol") or ("https" if self.request.is_secure() else "http")
            domain = context.get("domain") or settings.APP_FRONTEND_DOMAIN
            app_name = context.get("app_name") or settings.APP_NAME
            user = context.get("user") or self.request.user

        else:
            protocol = context.get("protocol") or "http"
            domain = context.get("domain") or settings.APP_FRONTEND_DOMAIN
            app_name = context.get("app_name") or settings.APP_NAME
            user = context.get("user")

        support_email = context.get("support_email") or settings.APP_SUPPORT_EMAIL
        frontend_url = context.get("frontend_url") or settings.APP_FRONTEND_URL

        context.update(
            {
                "domain": domain,
                "app_name": app_name,
                "protocol": protocol,
                "user": user,
                "support_email": support_email,
                "frontend_url": frontend_url,
            }
        )
        # Remove all objects from context that can't be pickled
        del context["view"]
        return context

    def render(self):
        context = make_context(self.get_context_data(), request=self.request)
        user = context.get("user")
        if user is not None:
            translation.activate(language=user.language)
        template = get_template(self.template_name)
        with context.bind_template(template.template):
            for node in template.template.nodelist:
                self._process_node(node, context)
        self._attach_body()
        translation.deactivate()

    def _process_node(self, node, context):
        attr = self._node_map.get(getattr(node, "name", ""))
        if attr is not None:
            setattr(self, attr, node.render(context).strip())

    def _attach_body(self):
        if self.body and self.html:
            self.attach_alternative(self.html, "text/html")
        elif self.html:
            self.body = self.html
            self.content_subtype = "html"

    def send_mail(self, to, *args, **kwargs):
        self.render()
        self.to = to
        self.cc = kwargs.pop("cc", None) or []
        self.bcc = kwargs.pop("bcc", None) or []
        self.reply_to = kwargs.pop("reply_to", None) or []
        self.from_email = kwargs.pop("from_email", settings.DEFAULT_FROM_EMAIL)
        #  Remove all objects that can't be pickled
        self.request = None
        super().send(*args, **kwargs)
