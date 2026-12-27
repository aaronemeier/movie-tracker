from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiExample, OpenApiResponse, extend_schema
from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from rest_framework_simplejwt.views import TokenViewBase

from . import serializers
from .serializers import UserTokenResponseSerializer


class TokenObtainPairView(TokenViewBase):
    """
    Takes a set of user credentials and returns an access and refresh JSON web
    token pair to prove the authentication of those credentials.
    """

    serializer_class = serializers.UserTokenObtainPairSerializer

    @extend_schema(responses={status.HTTP_200_OK: UserTokenResponseSerializer})
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


@extend_schema(
    responses={
        status.HTTP_204_NO_CONTENT: None,
        status.HTTP_400_BAD_REQUEST: OpenApiResponse(
            response=OpenApiTypes.OBJECT,
            examples=[
                OpenApiExample(
                    "invalid_token",
                    value={"errors": {"message": InvalidToken.default_detail, "code": InvalidToken.default_code}},
                    response_only=True,
                    status_codes=(status.HTTP_400_BAD_REQUEST,),
                )
            ],
        ),
    },
)
class TokenLogoutView(TokenViewBase):
    """
    Blacklists a refresh type JSON web token
    """

    serializer_class = serializers.BlacklistRefreshTokenSerializer

    def post(self, request: Request, *args, **kwargs) -> Response:
        serializer = self.get_serializer(data=request.data)

        try:
            serializer.is_valid(raise_exception=True)
        except TokenError as e:
            raise InvalidToken(e.args[0]) from e

        return Response(status=status.HTTP_204_NO_CONTENT)
