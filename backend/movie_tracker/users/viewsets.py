from typing import NoReturn, cast

from django.contrib.auth import get_user_model
from django.contrib.auth.base_user import AbstractBaseUser
from django.contrib.auth.models import AnonymousUser
from django.contrib.auth.tokens import default_token_generator
from django.db.models import QuerySet
from django.utils.timezone import now
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import NotFound
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.serializers import BaseSerializer
from rest_framework.throttling import BaseThrottle

from movie_tracker.core.exceptions import openapi_example_from_api_exception
from movie_tracker.media.tasks import sync_plex_watchlist as sync_plex_watchlist_task

from . import serializers, signals
from .emails import (
    AccountDeletedEmail,
    ActivationEmail,
    ConfirmationEmail,
    EmailChangedConfirmationEmail,
    EmailUpdateEmail,
    PasswordChangedConfirmationEmail,
    PasswordResetEmail,
)
from .exceptions import (
    CannotCreateUser,
    EmailAlreadyUsed,
    InvalidPassword,
    InvalidToken,
    InvalidUserId,
    PasswordRequirementNotMet,
)
from .models import User as UserModel
from .permissions import IsCurrentUserOrAdmin
from .serializers import UserCreateSerializer, UserSerializer
from .utils import encode_base64

User = cast(type[UserModel], get_user_model())


class UserViewSet(viewsets.ModelViewSet):
    serializer_class = UserSerializer
    queryset = User.objects.all()  # type: ignore
    permission_classes = [IsCurrentUserOrAdmin]
    token_generator = default_token_generator
    lookup_field = "username"
    lookup_url_kwarg = "username"
    throttle_scope = None

    def permission_denied(self, request, *args, **kwargs) -> NoReturn:
        if request.user.is_authenticated and self.action in [
            "update",
            "partial_update",
            "list",
            "retrieve",
        ]:
            raise NotFound()
        super().permission_denied(request, *args, **kwargs)

    def get_queryset(self) -> QuerySet:
        user = self.request.user
        queryset = super().get_queryset()
        if self.action == "list" and not user.is_staff:
            queryset = queryset.filter(username=user.username)
        return queryset

    def get_permissions(self):
        permission_class = {
            "create": [AllowAny],
            "activate": [AllowAny],
            "resend_activation": [AllowAny],
            "list": [IsCurrentUserOrAdmin],
            "reset_password": [AllowAny],
            "reset_password_confirm": [AllowAny],
            "update_password": [IsCurrentUserOrAdmin],
            "update_email": [IsCurrentUserOrAdmin],
            "update_email_confirm": [AllowAny],
            "destroy": [IsCurrentUserOrAdmin],
            "me": [IsCurrentUserOrAdmin] if self.request and self.request.method == "DELETE" else None,
        }.get(self.action)

        if permission_class is not None:
            self.permission_classes = permission_class

        return super().get_permissions()

    def get_serializer_class(self):
        serializer_class = {
            "create": serializers.UserCreateSerializer,
            "destroy": None,
            "me": (None if self.request and self.request.method == "DELETE" else serializers.UserSerializer),
            "activate": serializers.UidAndTokenSerializer,
            "resend_activation": serializers.SendEmailResetSerializer,
            "reset_password": serializers.SendEmailResetSerializer,
            "reset_password_confirm": serializers.PasswordResetConfirmSerializer,
            "update_password": serializers.SetPasswordSerializer,
            "update_email": serializers.UpdateEmailSerializer,
            "update_email_confirm": serializers.EmailUpdateConfirmSerializer,
        }.get(self.action)

        if serializer_class is not None:
            self.serializer_class = serializer_class

        return super().get_serializer_class()

    def get_object(self) -> AbstractBaseUser | AbstractBaseUser | AnonymousUser | AnonymousUser:
        if self.action == "me":
            return self.request.user
        return super().get_object()

    def get_throttles(self) -> list[BaseThrottle]:
        for throttle_action in ("reset_password", "resend_activation", "sync_plex_watchlist"):
            if self.action == throttle_action:
                self.throttle_scope = f"users.{throttle_action}"
        return super().get_throttles()

    @extend_schema(
        responses={
            status.HTTP_201_CREATED: UserCreateSerializer,
            status.HTTP_400_BAD_REQUEST: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                examples=[
                    openapi_example_from_api_exception(CannotCreateUser()),
                    openapi_example_from_api_exception(EmailAlreadyUsed()),
                    openapi_example_from_api_exception(PasswordRequirementNotMet()),
                ],
            ),
        },
    )
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)

    def perform_create(self, serializer: BaseSerializer[UserModel]) -> None:
        user = serializer.save()
        signals.user_registered.send(sender=self.__class__, user=user, request=self.request)
        context = {"user": user}
        to = [user.email]
        ActivationEmail(self.request, context).send_mail(to)

    def destroy(self, request: Request, *args, **kwargs) -> Response:
        instance = cast(UserModel, self.get_object())

        to = [instance.email]
        AccountDeletedEmail(self.request).send_mail(to)

        self.perform_destroy(instance)
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(["GET", "PUT", "PATCH", "DELETE"], detail=False)
    def me(self, request: Request, *args, **kwargs) -> Response:
        if request.method == "GET":
            return self.retrieve(request, *args, **kwargs)

        if request.method == "PUT":
            return self.update(request, *args, **kwargs)

        if request.method == "PATCH":
            return self.partial_update(request, *args, **kwargs)

        if request.method == "DELETE":
            return self.destroy(request, *args, **kwargs)

        return Response(status=status.HTTP_405_METHOD_NOT_ALLOWED)

    @extend_schema(
        responses={
            status.HTTP_204_NO_CONTENT: None,
            status.HTTP_400_BAD_REQUEST: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                examples=[
                    openapi_example_from_api_exception(InvalidUserId()),
                    openapi_example_from_api_exception(InvalidToken()),
                ],
            ),
        },
    )
    @action(["post"], detail=False)
    def activate(self, request: Request, *args, **kwargs) -> Response:
        serializer = cast(serializers.UidAndTokenSerializer, self.get_serializer(data=request.data))
        serializer.is_valid(raise_exception=True)
        user = serializer.user
        if user is None or user.is_active:
            return Response(status=status.HTTP_204_NO_CONTENT)

        user.is_active = True
        user.save()
        signals.user_activated.send(sender=self.__class__, user=user, request=self.request)

        context = {"user": user}
        to = [user.email]
        ConfirmationEmail(self.request, context).send_mail(to)

        return Response(status=status.HTTP_204_NO_CONTENT)

    @extend_schema(responses={status.HTTP_204_NO_CONTENT: None})
    @action(["post"], detail=False)
    def resend_activation(self, request: Request, *args, **kwargs) -> Response:
        serializer = cast(serializers.SendEmailResetSerializer, self.get_serializer(data=request.data))
        serializer.is_valid(raise_exception=True)
        user: UserModel = serializer.get_user(is_active=False)

        if user:
            context = {"user": user}
            to = [user.email]
            ActivationEmail(self.request, context).send_mail(to)

        return Response(status=status.HTTP_204_NO_CONTENT)

    @extend_schema(
        request=None,
        responses={
            status.HTTP_202_ACCEPTED: None,
            status.HTTP_400_BAD_REQUEST: OpenApiResponse(response=OpenApiTypes.OBJECT),
        },
    )
    @action(["post"], detail=False)
    def sync_plex_watchlist(self, request: Request, *args, **kwargs) -> Response:
        user: UserModel = request.user  # type: ignore
        if not user.plex_watchlist_rss_url:
            return Response({"detail": "No Plex watchlist RSS URL configured."}, status=status.HTTP_400_BAD_REQUEST)

        sync_plex_watchlist_task.delay(user.pk)
        return Response(status=status.HTTP_202_ACCEPTED)

    @extend_schema(
        responses={
            status.HTTP_204_NO_CONTENT: None,
            status.HTTP_400_BAD_REQUEST: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                examples=[
                    openapi_example_from_api_exception(PasswordRequirementNotMet()),
                    openapi_example_from_api_exception(InvalidPassword()),
                ],
            ),
        },
    )
    @action(["post"], detail=False)
    def update_password(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = self.request.user

        user.set_password(serializer.data["new_password"])
        user.save()

        PasswordChangedConfirmationEmail(self.request, context={"user": user}).send_mail(to=[user.email])

        return Response(status=status.HTTP_204_NO_CONTENT)

    @extend_schema(responses={status.HTTP_204_NO_CONTENT: None})
    @action(["post"], detail=False)
    def reset_password(self, request: Request, *args, **kwargs) -> Response:
        serializer = cast(serializers.SendEmailResetSerializer, self.get_serializer(data=request.data))
        serializer.is_valid(raise_exception=True)
        user: UserModel = serializer.get_user()

        if user:
            context = {"user": user}
            to = [user.email]
            PasswordResetEmail(self.request, context).send_mail(to)

        return Response(status=status.HTTP_204_NO_CONTENT)

    @extend_schema(
        responses={
            status.HTTP_204_NO_CONTENT: None,
            status.HTTP_400_BAD_REQUEST: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                examples=[
                    openapi_example_from_api_exception(InvalidUserId()),
                    openapi_example_from_api_exception(InvalidToken()),
                ],
            ),
        },
    )
    @action(["post"], detail=False)
    def reset_password_confirm(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        serializer.user.set_password(serializer.data["new_password"])
        if hasattr(serializer.user, "last_login"):
            serializer.user.last_login = now()
        serializer.user.save()

        context = {"user": serializer.user}
        to = [serializer.user.email]
        PasswordChangedConfirmationEmail(self.request, context).send_mail(to)

        return Response(status=status.HTTP_204_NO_CONTENT)

    @extend_schema(
        responses={
            status.HTTP_204_NO_CONTENT: None,
            status.HTTP_400_BAD_REQUEST: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                examples=[
                    openapi_example_from_api_exception(InvalidPassword()),
                ],
            ),
        },
    )
    @action(["post"], detail=False)
    def update_email(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        new_email = serializer.data["new_email"]

        user: UserModel = self.request.user  # type: ignore
        context = {"user": user, "new_email": encode_base64(new_email)}
        to = [user.email]
        EmailUpdateEmail(self.request, context).send_mail(to)

        return Response(status=status.HTTP_204_NO_CONTENT)

    @extend_schema(
        responses={
            status.HTTP_204_NO_CONTENT: None,
            status.HTTP_400_BAD_REQUEST: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                examples=[
                    openapi_example_from_api_exception(InvalidUserId()),
                    openapi_example_from_api_exception(InvalidToken()),
                ],
            ),
        },
    )
    @action(["post"], detail=False)
    def update_email_confirm(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        new_email = serializer.data["new_email"]

        serializer.user.email = new_email
        serializer.user.save()

        context = {"user": serializer.user}
        to = [serializer.user.email]
        EmailChangedConfirmationEmail(self.request, context).send_mail(to)

        return Response(status=status.HTTP_204_NO_CONTENT)
