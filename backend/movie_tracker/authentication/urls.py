from django.urls import path
from rest_framework_simplejwt import views as simple_jwt_views

from . import views

app_name = "authentication"

urlpatterns = [
    path("token/", views.TokenObtainPairView.as_view(), name="token-login"),
    path("token/refresh/", simple_jwt_views.TokenRefreshView.as_view(), name="token-refresh"),
    path("token/logout/", views.TokenLogoutView.as_view(), name="token-logout"),
]
