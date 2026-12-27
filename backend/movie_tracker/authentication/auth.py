from django.contrib.auth import get_user_model
from django.contrib.auth.models import AbstractUser
from django.db.models import Model

UserModel: type[AbstractUser | Model] = get_user_model()


class EmailOrUsernameAuthenticationBackend:
    @staticmethod
    def authenticate(request, username=None, password=None):
        kwargs = {"email": username}

        try:
            user = UserModel.objects.get(**kwargs)
            if user.is_active and user.check_password(password):
                return user
        except UserModel.DoesNotExist:
            pass

        return None

    @staticmethod
    def get_user(user_id):
        try:
            return UserModel.objects.get(pk=user_id)

        except UserModel.DoesNotExist:
            return None
