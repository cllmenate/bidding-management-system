from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from django.contrib.auth.views import LoginView, LogoutView


class CustomTokenObtainPairView(TokenObtainPairView):
    throttle_scope = "auth"


class CustomTokenRefreshView(TokenRefreshView):
    throttle_scope = "auth"

class UnifiedLoginView(LoginView):
    template_name = "authentication/login.html"
    redirect_authenticated_user = True

class UnifiedLogoutView(LogoutView):
    next_page = 'login'
