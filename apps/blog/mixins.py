# Python modules
from typing import Any

# Django REST Framework modules
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.serializers import Serializer
from rest_framework.status import HTTP_200_OK

# Django modules
from django.core.cache import cache
from django.db.models import Count, Q, QuerySet
from django.shortcuts import get_object_or_404

# Project modules
from apps.blog.models import Post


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


class PostMixin:
    """Find a post or answer 404. Written once for all actions."""

    def get_posts(self) -> QuerySet[Post]:
        """Post with author, category, tags and comments_count : no N+1."""
        return (
            Post.objects.select_related("author", "category")
            .prefetch_related("tags")
            .annotate(comments_count=Count("comments"))
        )

    def get_post(self, request: Request, pk: int, published_only: bool = False) -> Post:
        """A published post, or a draft of the current user. Anything else: 404."""
        visible = Q(status=Post.Status.PUBLISHED)
        if not published_only and request.user.is_authenticated:
            visible |= Q(author=request.user)
        return get_object_or_404(self.get_posts().filter(visible), pk=pk)
