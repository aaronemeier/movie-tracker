from movie_tracker.core.exceptions import ClientException


class SubscriptionNotAllowedForMediaType(ClientException):
    default_detail = "Subscription is only allowed for TV Shows and Movies."
    default_code = "subscription_not_allowed_for_media_type"


class SubscriptionAlreadyExists(ClientException):
    default_detail = "Subscription to media already exists."
    default_code = "subscription_already_exists"


class InvalidIMDBId(ClientException):
    default_detail = "Please enter a valid IMDB id."
    default_code = "invalid_imdb_id"
