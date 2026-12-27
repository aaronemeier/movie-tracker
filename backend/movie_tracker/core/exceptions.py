from django.core.exceptions import PermissionDenied
from django.core.exceptions import ValidationError as DjangoValidationError
from django.http import Http404
from drf_spectacular.utils import OpenApiExample
from rest_framework import exceptions as rest_exceptions
from rest_framework import status
from rest_framework.exceptions import APIException, ValidationError
from rest_framework.fields import get_error_detail
from rest_framework.response import Response
from rest_framework.views import set_rollback
from rest_framework_simplejwt.exceptions import DetailDictMixin


def exception_handler(exc, context):
    """
    Returns the response that should be used for any given exception.

    By default we handle the REST framework `APIException`, and also
    Django's built-in `Http404` and `PermissionDenied` exceptions.

    Any unhandled exceptions may return `None`, which will cause a 500 error
    to be raised.
    """

    # Workaround to support handling validation errors from model methods
    if isinstance(exc, DjangoValidationError):
        exc = ValidationError(detail=get_error_detail(exc))

    elif isinstance(exc, Http404):
        exc = rest_exceptions.NotFound(*exc.args)

    elif isinstance(exc, PermissionDenied):
        exc = rest_exceptions.PermissionDenied(*exc.args)

    if isinstance(exc, rest_exceptions.APIException):
        headers = {}
        if getattr(exc, "auth_header", None):
            headers["WWW-Authenticate"] = exc.auth_header  # noqa

        if getattr(exc, "wait", None):
            headers["Retry-After"] = f"{exc.wait:d}"  # noqa

        if isinstance(exc.detail, list | dict):
            details = exc.get_full_details()
            # Special case for DRF SimpleJWT errors
            if isinstance(exc, DetailDictMixin):
                try:
                    details = [details["detail"]]
                except KeyError:
                    pass
            data = {"errors": details}

        else:
            data = {"errors": [exc.get_full_details()]}

        set_rollback()
        return Response(data, status=exc.status_code, headers=headers)

    return None


class ServiceUnavailable(APIException):
    status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    default_detail = "Service temporarily unavailable, try again later."
    default_code = "service_unavailable"


class ClientException(APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "Unknown error occurred"
    default_code = "unknown_error"


def openapi_example_from_api_exception(exception: APIException, name: str | None = None) -> OpenApiExample:
    if isinstance(exception, ValidationError):
        return OpenApiExample(
            name if name is not None else exception.default_code,
            value={
                "errors": exception.get_full_details(),
            },
            response_only=True,
            status_codes=(exception.status_code,),
        )

    return OpenApiExample(
        name if name is not None else exception.default_code,
        value={
            "errors": [
                {
                    "code": exception.default_code,
                    "message": exception.default_detail,
                }
            ],
        },
        response_only=True,
        status_codes=(exception.status_code,),
    )
