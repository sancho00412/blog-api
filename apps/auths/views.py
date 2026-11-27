# Django REST Framework modules
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.status import HTTP_200_OK, HTTP_201_CREATED
from rest_framework.viewsets import ViewSet
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView

# Project modules
from apps.abstracts.mixins import ValidationMixin
from apps.auths.constants import ACCESS_TOKEN_HEADER, REFRESH_TOKEN_HEADER
from apps.auths.models import User
from apps.auths.serializers import LoginSerializer, RegisterSerializer, UserSerializer


class UserViewSet(ValidationMixin, ViewSet):
    """Register, log in, see and change your own profile."""

    @action(detail=False, methods=["post"], permission_classes=[AllowAny])
    def register(self, request: Request) -> Response:
        serializer = self.get_valid_serializer(RegisterSerializer, data=request.data)
        serializer.save()
        return Response(serializer.data, status=HTTP_201_CREATED)

    @action(detail=False, methods=["post"], permission_classes=[AllowAny])
    def login(self, request: Request) -> Response:
        serializer = self.get_valid_serializer(LoginSerializer, data=request.data)
        user: User = serializer.validated_data["user"]
        refresh: RefreshToken = RefreshToken.for_user(user)
        headers: dict[str, str] = {
            ACCESS_TOKEN_HEADER: str(refresh.access_token),
            REFRESH_TOKEN_HEADER: str(refresh),
        }
        return Response(UserSerializer(user).data, status=HTTP_200_OK, headers=headers)

    @action(detail=False, methods=["get", "patch"])
    def me(self, request: Request) -> Response:
        if request.method == "GET":
            return Response(UserSerializer(request.user).data, status=HTTP_200_OK)
        serializer = self.get_valid_serializer(
            UserSerializer, instance=request.user, data=request.data, partial=True
        )
        serializer.save()
        return Response(serializer.data, status=HTTP_200_OK)


class TokenRefreshHeaderView(TokenRefreshView):
    """Like TokenRefreshView, but the new access token comes in a header."""

    def post(self, request: Request, *args: object, **kwargs: object) -> Response:
        response: Response = super().post(request, *args, **kwargs)
        response[ACCESS_TOKEN_HEADER] = response.data.pop("access")
        return response
