# Django REST Framework modules
from rest_framework.routers import SimpleRouter

# Django modules
from django.urls import URLPattern, path

# Project modules
from apps.auths.views import TokenRefreshHeaderView, UserViewSet

router = SimpleRouter(trailing_slash=False)
router.register("users", UserViewSet, basename="users")

urlpatterns: list[URLPattern] = [
    path("token/refresh", TokenRefreshHeaderView.as_view(), name="token/refresh"),
    *router.urls,
]
