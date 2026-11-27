"""Code shared by the views of all apps."""

# python modules
from typing import Any

# Django REST Framework modules
from rest_framework.serializers import Serializer


class ValidationMixin:
    """Check the data with a serializer or answer 400."""

    def get_valid_serializer(self, serializer_class: type[Serializer], **kwargs: Any) -> Serializer:
        """Return a valid serializer. Wrong data raises validationError -> 400."""
        serializer: Serializer = serializer_class(**kwargs)
        serializer.is_valid(raise_exception=True)
        return serializer
