from movie_tracker.core.emails import BaseEmailMessage

TEMPLATE_DIRECTORY = "media/email"


class ReleaseEmail(BaseEmailMessage):
    template_name = f"{TEMPLATE_DIRECTORY}/release.html"
