# Python modules
from typing import Any

# Django REST Framework modules
from rest_framework.serializers import (
    CharField,
    EmailField,
    ModelSerializer,
    Serializer,
    ValidationError,
)

# Django modules
from django.contrib.auth.password_validation import validate_password

# Project modules
from apps.auths.constants import EMAIL_TAKEN_MESSAGE, INVALID_CREDENTIALS_MESSAGE
from apps.auths.models import User


class UserSerializer(ModelSerializer):
    """The user's data. Only first_name and last_name can be changed."""

    class Meta:
        model = User
        fields = ("id", "email", "first_name", "last_name")
        read_only_fields = ("id", "email")


class RegisterSerializer(ModelSerializer):
    """Register a new user. The password goes in, but never comes out."""

    class Meta:
        model = User
        fields = ("id", "email", "first_name", "last_name", "password")
        read_only_fields = ("id",)
        extra_kwargs = {
            "password": {"write_only": True},
            "email": {"validators": []},
        }

    def validate_email(self, value: str) -> str:
        email: str = User.objects.normalize_email(value)
        if User.objects.filter(email=email).exists():
            raise ValidationError(EMAIL_TAKEN_MESSAGE)
        return email

    def validate_password(self, value: str) -> str:
        validate_password(value)
        return value

    def create(self, validated_data: dict[str, Any]) -> User:
        return User.objects.create_user(**validated_data)


class LoginSerializer(Serializer):
    """Email + password -> the user, or one error message."""

    email = EmailField()
    password = CharField(write_only=True)

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        user: User | None = User.objects.filter(
            email=User.objects.normalize_email(attrs["email"])
        ).first()
        if user is None or not user.is_active or not user.check_password(attrs["password"]):
            raise ValidationError(INVALID_CREDENTIALS_MESSAGE)
        attrs["user"] = user
        return attrs
