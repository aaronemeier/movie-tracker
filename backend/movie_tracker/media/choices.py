from django.db.models import IntegerChoices


class MediaType(IntegerChoices):
    MOVIE = 0
    SHOW = 1
    EPISODE = 2
    UNKNOWN = 3

    @staticmethod
    def get_media_type_by_result_type(result_type):
        for value in MediaType.values:
            if result_type == value:
                return value
        return MediaType.UNKNOWN


class MediaSearchType(IntegerChoices):
    ALL = 0
    MOVIE = 1
    SHOW = 2
    IMDB = 3
