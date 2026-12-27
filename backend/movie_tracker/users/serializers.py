import uuid
from typing import cast

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core import exceptions as django_exceptions
from django.db import IntegrityError, transaction
from rest_framework import serializers
from rest_framework.utils.serializer_helpers import ReturnDict

from movie_tracker.media.tasks import sync_plex_watchlist

from . import utils
from .exceptions import (
    CannotCreateUser,
    EmailAlreadyUsed,
    InvalidPassword,
    InvalidToken,
    InvalidUserId,
    PasswordRequirementNotMet,
)
from .models import User as UserModel
from .utils import generate_username

User = cast(type[UserModel], get_user_model())


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            "username",
            "email",
            "language",
            "send_notifications",
            "send_daily_notifications",
            "calendar_enabled",
            "calendar_url",
            "plex_watchlist_rss_url",
            "is_superuser",
        )
        read_only_fields = ("username", "email", "calendar_url", "is_superuser")

    def update(self, instance: UserModel, validated_data: dict) -> UserModel:
        email_field = User.get_email_field_name()
        if email_field in validated_data:
            instance_email = instance.email
            if instance_email != validated_data[email_field]:
                instance.is_active = False
                instance.save(update_fields=["is_active"])

        if instance.calendar_enabled and not validated_data.get("calendar_enabled", False):
            instance.calendar_uuid = uuid.uuid4()
            instance.save(update_fields=["calendar_uuid"])

        old_plex_url = instance.plex_watchlist_rss_url
        new_plex_url = validated_data.get("plex_watchlist_rss_url", old_plex_url)

        instance = super().update(instance, validated_data)

        if new_plex_url and new_plex_url != old_plex_url:
            transaction.on_commit(lambda: sync_plex_watchlist.delay(instance.pk))

        return instance


class UserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(style={"input_type": "password"}, write_only=True)

    class Meta:
        model = User
        fields = ("username", "email", "password", "language")
        read_only_fields = ("username",)

    def validate(self, attrs: dict) -> dict:
        self._validate_email_uniqueness(attrs.get("email"))

        try:
            validate_password(
                attrs.get("password", ""),
                User(**attrs),  # noqa
            )
        except django_exceptions.ValidationError as e:
            raise PasswordRequirementNotMet from e

        return attrs

    @staticmethod
    def _validate_email_uniqueness(email: str | None):
        if email is not None:
            try:
                UserModel.objects.get(email=email.lower())
                raise EmailAlreadyUsed
            except UserModel.DoesNotExist:
                pass

    def create(self, validated_data: dict) -> UserModel:
        try:
            return self._perform_create(validated_data)
        except IntegrityError as e:
            raise CannotCreateUser from e

    @staticmethod
    def _perform_create(validated_data):
        validated_data["is_active"] = False
        return User.objects.create_user(username=generate_username(), **validated_data)


class UserFunctionsMixin:
    data: ReturnDict

    def get_user(self, is_active=True):
        try:
            user = User.objects.get(is_active=is_active, email=self.data.get("email", ""))
            if user.has_usable_password():
                return user
        except User.DoesNotExist:
            pass
        return None


class SendEmailResetSerializer(UserFunctionsMixin, serializers.Serializer):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.email_field = User.get_email_field_name()
        self.fields[self.email_field] = serializers.EmailField()


class UidAndTokenSerializer(serializers.Serializer):
    uid = serializers.CharField(required=True)
    token = serializers.CharField(required=True)
    user: UserModel | None = None

    def validate(self, attrs):
        validated_data = super().validate(attrs)
        try:
            uid = utils.decode_base64(self.initial_data.get("uid", ""))
            self.user = User.objects.get(pk=uid)

        except (User.DoesNotExist, ValueError, TypeError, OverflowError) as e:
            raise InvalidUserId from e

        token_generator = self.context["view"].token_generator
        if token_generator.check_token(self.user, self.initial_data.get("token", "")):
            return validated_data

        raise InvalidToken


class PasswordSerializer(serializers.Serializer):
    new_password = serializers.CharField(style={"input_type": "password"})
    user: UserModel | None = None

    def validate(self, attrs):
        user = self.context["request"].user or self.user
        try:
            validate_password(attrs["new_password"], user)

        except django_exceptions.ValidationError as e:
            raise PasswordRequirementNotMet from e

        return super().validate(attrs)


class CurrentPasswordSerializer(serializers.Serializer):
    current_password = serializers.CharField(style={"input_type": "password"})

    def validate_current_password(self, value):
        if self.context["request"].user.check_password(value):
            return value
        raise InvalidPassword


class EmailSerializer(serializers.ModelSerializer):
    new_email = serializers.EmailField(required=True, source="email")

    class Meta:
        model = User
        fields = ("new_email",)
        abstract = True


class SetPasswordSerializer(PasswordSerializer, CurrentPasswordSerializer):
    pass


class PasswordResetConfirmSerializer(UidAndTokenSerializer, PasswordSerializer):
    pass


class UpdateEmailSerializer(EmailSerializer, CurrentPasswordSerializer):
    class Meta:
        model = User
        fields = ("new_email", "current_password")


class EmailUpdateConfirmSerializer(EmailSerializer, UidAndTokenSerializer):
    class Meta:
        model = User
        fields = ("new_email", "uid", "token")
