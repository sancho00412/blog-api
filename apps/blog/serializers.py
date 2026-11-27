# Django REST Framework modules
from rest_framework.serializers import IntegerField, ModelSerializer

# Project modules
from apps.auths.models import User
from apps.blog.models import Category, Comment, Post, Tag


class CategorySerializer(ModelSerializer):
    class Meta:
        model = Category
        fields = ("id", "name", "slug")


class TagSerializer(ModelSerializer):
    class Meta:
        model = Tag
        fields = ("id", "name", "slug")


class AuthorSerializer(ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "first_name", "last_name")


class PostListSerializer(ModelSerializer):
    """A post in the list: author, category and tags are objects"""

    author = AuthorSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    comments_count = IntegerField(read_only=True)

    class Meta:
        model = Post
        fields = (
            "id",
            "title",
            "slug",
            "author",
            "category",
            "tags",
            "comments_count",
            "created_at",
        )


class PostDetailSerializer(PostListSerializer):
    """One post: the list fields + body and updated_at"""

    class Meta(PostListSerializer.Meta):
        fields = (*PostListSerializer.Meta.fields, "body", "updated_at")


class PostWriteSerializer(ModelSerializer):
    """Input for creating and changing a post: category and tags are ids."""

    class Meta:
        model = Post
        fields = ("title", "body", "category", "tags", "status")


class CommentSerializer(ModelSerializer):
    """The client sends only body. The author comes from the request."""

    author = AuthorSerializer(read_only=True)

    class Meta:
        model = Comment
        fields = ("id", "author", "body", "created_at")
        read_only_fields = ("id", "created_at")
