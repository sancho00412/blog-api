#Django REST Framework modules
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny, BasePermission
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.status import HTTP_200_OK
from rest_framework.viewsets import ViewSet

#Project modules
from apps.blog.constants import(
    CACHE_TIMEOUT, 
    CATEGORIES_CACHE_KEY,
    POST_PAGE_SIZE, 
    TAGS_CACHES_KEY,
)
from apps.blog.mixins import CachedListMixin, PostMixin
from apps.blog.models import Category, Post, Tag
from apps.blog.serializers import (
    CategorySerializer,
    PostDetailSerializer,
    PostListSerializer,
    TagSerializer,
)

CATEGORY_QUERY_PARAM: str = "category"
PUBLIC_ACTIONS: tuple[str, ...] = ("list", "retrieve")

class PostPagination(PageNumberPagination):
    page_size  = POST_PAGE_SIZE


class CategoryViewSet(CachedListMixin, ViewSet):
    queryset = Category.objects.order_by("name")
    serializer_class = CategorySerializer
    cache_key = CATEGORIES_CACHE_KEY
    cache_timeout = CACHE_TIMEOUT


class TagViewSet(CachedListMixin, ViewSet):
    queryset = Tag.objects.order_by("name")
    serializer_class = TagSerializer
    cache_key = TAGS_CACHES_KEY
    cache_timeout = CACHE_TIMEOUT
    

class PostViewSet(PostMixin, ViewSet):
    lookup_value_regex = r"\d+"

    def get_permissions(self) -> list[BasePermission]:
        if self.action in PUBLIC_ACTIONS:
            return [AllowAny()]
        return super().get_permissions()

    def list(self, request: Request) -> Response:
        posts = self.get_posts().filter(status=Post.Status.PUBLISHED).order_by("-created_at")
        category_slug: str | None = request.query_params.get(CATEGORY_QUERY_PARAM)
        if category_slug:
            posts = posts.filter(categor__slug=category_slug)

        paginator = PostPagination()
        page = paginator.paginate_queryset(posts, request, view=self)
        return paginator.get_paginated_response(PostListSerializer(page, many=True).data)

    def retrieve(self, request: Request, pk: int) -> Response:
        post: Post = self.get_post(request, pk)
        return Response(PostDetailSerializer(post).data, status=HTTP_200_OK)