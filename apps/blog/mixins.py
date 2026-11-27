#Python modules
from typing import Any

#Django REST Framework modules
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.serializers import Serializer
from rest_framework.status import HTTP_200_OK

#Django modules
from django.core.cache import cache
from django.db.models import QuerySet

class CachedListMixin:
    """list() for everyone, with the answer kept in the Redis cache."""

    permission_classes = (AllowAny,)
    queryset: QuerySet
    serializer_class: type[Serializer]
    cache_key: str
    cache_timeout: int

    def list(self, request: Request) -> Response:
        data: list[dict[str, Any]] | None = cache.get(self.cache_key)
        if data is None:
            data = self.serializer_class(self.queryset, many=True).data
            cache.set(self.cache_key, data, self.cache_timeout)
        return Response(data, status=HTTP_200_OK)