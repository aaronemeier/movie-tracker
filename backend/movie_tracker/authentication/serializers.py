from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.tokens import RefreshToken

from movie_tracker.users.serializers import UserSerializer


class UserTokenResponseSerializer(serializers.Serializer):
    # Dummy class used for generating the correct schema
    user = UserSerializer(read_only=True)
    refresh = serializers.CharField(read_only=True)
    access = serializers.CharField(read_only=True)


class UserTokenObtainPairSerializer(TokenObtainPairSerializer):
    user = UserSerializer(read_only=True)
    refresh = serializers.CharField(read_only=True)
    access = serializers.CharField(read_only=True)
    username = serializers.CharField(write_only=True)

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)

        # Best practice for JWT is to only store none-personal info in the token
        token["is_superuser"] = user.is_superuser
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        data["user"] = UserSerializer(self.user).data
        return data


class BlacklistRefreshTokenSerializer(serializers.Serializer):
    token = serializers.CharField(write_only=True)

    def validate(self, attrs):
        token = RefreshToken(attrs["token"])
        token.blacklist()
        return attrs
