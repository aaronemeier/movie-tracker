import uuid
from datetime import date, datetime, timedelta

import factory
from django.conf import settings
from django.contrib.auth import get_user_model
from django.db.models import Model
from factory import Faker, PostGenerationMethodCall
from factory.django import DjangoModelFactory

from movie_tracker.media.choices import MediaType
from movie_tracker.media.models import MediaItem, Subscription
from movie_tracker.users.models import User as UserModel

User: type[UserModel | Model] = get_user_model()
DEFAULT_PASSWORD = "0password!"


class UserFactory(DjangoModelFactory):
    username = factory.LazyFunction(lambda: uuid.uuid4().hex[:30])
    is_staff = False
    password = PostGenerationMethodCall("set_password", DEFAULT_PASSWORD)
    email = Faker("email")

    language = settings.LANGUAGES[0][0]
    send_notifications = True
    send_daily_notifications = False
    calendar_enabled = False

    class Meta:
        model = UserModel
        django_get_or_create = ["username"]


class UserFullFactory(UserFactory):
    username = Faker("pystr", min_chars=150, max_chars=150)
    first_name = Faker("pystr", min_chars=150, max_chars=150)
    last_name = Faker("pystr", min_chars=150, max_chars=150)
    language = "de-ch"
    send_notifications = True
    send_daily_notifications = True
    calendar_enabled = True


class MediaItemMovieFactory(DjangoModelFactory):
    # Search result infos
    imdb_id = "tt0407887"
    media_type = MediaType.MOVIE
    title = "The Dark Knight"
    year_start = 2008
    year_end: int | None = None
    image_url = "https://m.media-amazon.com/images/M/MV5BMTMxNTMwODM0NF5BMl5BanBnXkFtZTcwODAyMTk2Mw@@._V1_SX300.jpg"

    # Additional infos
    all_data_gathered = True
    release_date = date(2008, 9, 9)
    genre = "Action, Crime, Drama"
    director = "Christopher Nolan"
    writer = "Jonathan Nolan, Christopher Nolan"
    actors = "Christian Bale, Heath Ledger, Aaron Eckhart, Michael Caine"
    plot = (
        "When the menace known as the Joker wreaks havoc and chaos on the people of Gotham, the caped crusader "
        "must come to terms with one of the greatest psychological tests of his ability to fight injustice."
    )

    # Movie Infos
    dvd_release_date = date(2008, 9, 9)

    # Show Infos
    total_seasons = None

    # Episode Infos
    show = None
    season = None
    episode = None

    class Meta:
        model = MediaItem


class MediaItemMovieBaseFactory(DjangoModelFactory):
    imdb_id = "tt0407887"
    media_type = MediaType.MOVIE
    title = "The Departed"
    year_start = 2006
    year_end = None
    image_url = "https://m.media-amazon.com/images/M/MV5BMTI1MTY2OTIxNV5BMl5BanBnXkFtZTYwNjQ4NjY3._V1_SX300.jpg"

    all_data_gathered = False

    class Meta:
        model = MediaItem


class MediaItemMovieUnreleasedFactory(MediaItemMovieFactory):
    # Using a different imdb_id to avoid conflicts with the released one
    imdb_id = "tt1234567"
    title = "The Dark Knight (Unreleased)"
    year_start = datetime.now().year + 1
    year_end = None

    release_date = datetime.now() + timedelta(days=2)
    dvd_release_date = datetime.now() + timedelta(days=2)


class MediaItemShowFactory(DjangoModelFactory):
    # Search result infos
    imdb_id = "tt2575988"
    media_type = MediaType.SHOW
    title = "Silicon Valley"
    year_start = 2014
    year_end: int | None = 2019
    image_url = (
        "https://m.media-amazon.com/images/M/"
        "MV5BM2Q5YjNjZWMtYThmYy00N2ZjLWE2NDctNmZjMmZjYWE2NjEwXkEyXkFqcGdeQXVyMTAzMDM4MjM0._V1_SX300.jpg"
    )

    # Additional infos
    all_data_gathered = True
    release_date = date(2014, 4, 6)
    genre = "Comedy"
    director = ""
    writer = ""
    actors = "Thomas Middleditch, T.J. Miller, Josh Brener"
    plot = (
        "In the high-tech gold rush of modern Silicon Valley, the people most qualified to succeed are the least "
        "capable of handling success. A comedy partially inspired by Mike Judge's own experiences as a Silicon "
        "Valley engineer in the late 1980s."
    )

    # Movie Infos
    dvd_release_date = None

    # Show Infos
    total_seasons = 6

    # Episode Infos
    show = None
    season = None
    episode = None

    class Meta:
        model = MediaItem


class MediaItemEpisodeFactory(DjangoModelFactory):
    # Search result infos
    imdb_id = "tt8270792"
    media_type = MediaType.EPISODE
    title = "Artificial Lack of Intelligence"
    year_start = 2019
    year_end: int | None = None
    image_url = (
        "https://m.media-amazon.com/images/M/"
        "MV5BM2Q5YjNjZWMtYThmYy00N2ZjLWE2NDctNmZjMmZjYWE2NjEwXkEyXkFqcGdeQXVyMTAzMDM4MjM0._V1_SX300.jpg"
    )

    # Additional infos
    all_data_gathered = True
    release_date: date | None = date(2019, 10, 27)
    genre = "Comedy"
    director = "Mike Judge"
    writer = "Ron Weiner, Mike Judge, John Altschuler"
    actors = "Thomas Middleditch, Josh Brener, Martin Starr"
    plot = (
        "Richard discovers his promise that Pied Piper won't collect user data is under threat; "
        "Jared longs for the past; Gilfoyle gets creative in dealing with Dinesh."
    )

    # Movie Infos
    dvd_release_date = None

    # Show Infos
    total_seasons = None

    # Episode Infos
    show = factory.SubFactory(MediaItemShowFactory)
    season = 6
    episode = 1

    class Meta:
        model = MediaItem


class MediaItemShowUnreleasedFactory(MediaItemShowFactory):
    # Search result infos
    imdb_id = "tt0000001"
    media_type = MediaType.SHOW
    title = "Unreleased Show"
    year_start = 2010
    year_end = None

    # Additional infos
    release_date = date(2010, 1, 1)

    class Meta:
        model = MediaItem


class MediaItemEpisodeUnreleasedFactory(MediaItemEpisodeFactory):
    # Search result infos
    imdb_id = "tt0000002"
    media_type = MediaType.EPISODE
    title = "Unreleased Episode"
    year_start = datetime.now().year + 1

    # Additional infos
    release_date = None

    # Episode Infos
    show = factory.SubFactory(MediaItemShowUnreleasedFactory)
    season = 10
    episode = 1

    class Meta:
        model = MediaItem


class SubscriptionFactory(DjangoModelFactory):
    user = factory.SubFactory(UserFactory)
    media = factory.SubFactory(MediaItemMovieUnreleasedFactory)

    class Meta:
        model = Subscription
