# Django REST Framework modules
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny, BasePermission, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.status import HTTP_200_OK, HTTP_201_CREATED, HTTP_204_NO_CONTENT
from rest_framework.viewsets import ViewSet
from rest_framework.decorators import action

# Project modules
from apps.blog.constants import (
    CACHE_TIMEOUT,
    CATEGORIES_CACHE_KEY,
    POST_PAGE_SIZE,
    TAGS_CACHES_KEY,
)
from apps.blog.mixins import CachedListMixin, PostMixin
from apps.blog.models import Category, Comment, Post, Tag
from apps.blog.serializers import (
    CategorySerializer,
    PostDetailSerializer,
    PostListSerializer,
    PostWriteSerializer,
    TagSerializer,
    CommentSerializer,
)
from apps.abstracts.mixins import ValidationMixin
from apps.blog.permissions import IsAuthorStaffForDelete
from apps.blog.tasks import send_new_comment_email

CATEGORY_QUERY_PARAM: str = "category"
PUBLIC_ACTIONS: tuple[str, ...] = ("list", "retrieve")


class PostPagination(PageNumberPagination):
    page_size = POST_PAGE_SIZE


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


class PostViewSet(PostMixin, ValidationMixin, ViewSet):
    lookup_value_regex = r"\d+"

    def get_permissions(self) -> list[BasePermission]:
        if self.action in PUBLIC_ACTIONS or (
            self.action == "comments" and self.request.method == "GET"
        ):
            return [AllowAny()]
        return [IsAuthenticated(), IsAuthorStaffForDelete()]

    def list(self, request: Request) -> Response:
        posts = self.get_posts().filter(status=Post.Status.PUBLISHED).order_by("-created_at")
        category_slug: str | None = request.query_params.get(CATEGORY_QUERY_PARAM)
        if category_slug:
            posts = posts.filter(category__slug=category_slug)

        paginator = PostPagination()
        page = paginator.paginate_queryset(posts, request, view=self)
        return paginator.get_paginated_response(PostListSerializer(page, many=True).data)

    def retrieve(self, request: Request, pk: int) -> Response:
        post: Post = self.get_post(request, pk)
        return Response(PostDetailSerializer(post).data, status=HTTP_200_OK)

    def create(self, request: Request) -> Response:
        serializer = self.get_valid_serializer(PostWriteSerializer, data=request.data)
        post: Post = serializer.save(author=request.user)
        return Response(self._detail_data(post), status=HTTP_201_CREATED)

    def partial_update(self, request: Request, pk: int) -> Response:
        post: Post = self.get_post(request, pk)
        self.check_object_permissions(request, post)
        serializer = self.get_valid_serializer(
            PostWriteSerializer, instance=post, data=request.data, partial=True
        )
        serializer.save()
        return Response(self._detail_data(post), status=HTTP_200_OK)

    def destroy(self, request: Request, pk: int) -> Response:
        post: Post = self.get_post(request, pk)
        self.check_object_permissions(request, post)
        post.delete()
        return Response(status=HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["get", "post"], url_path="comments")
    def comments(self, request: Request, pk: int) -> Response:
        post: Post = self.get_post(request, pk, published_only=True)

        if request.method == "GET":
            comments = post.comments.select_related("author").order_by("created_at")
            return Response(CommentSerializer(comments, many=True).data, status=HTTP_200_OK)

        serializer = self.get_valid_serializer(CommentSerializer, data=request.data)
        comment: Comment = serializer.save(post=post, author=request.user)
        if post.author_id != request.user.id:
            send_new_comment_email.delay(comment.id)
        return Response(serializer.data, status=HTTP_201_CREATED)

    def _detail_data(self, post: Post) -> dict:
        """Read the post again with comments_count and answer in the 'one post' format."""
        return PostDetailSerializer(self.get_posts().get(pk=post.pk)).data
