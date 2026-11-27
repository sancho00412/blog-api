#Django REST Framework modules
from rest_framework.serializers import ModelSerializer

#Project modules
from apps.blog.models import Category, Tag

class CategorySerializer(ModelSerializer):
    class Meta:
        model = Category
        fields = ("id", "name", "slug")

class TagSerializer(ModelSerializer):
    class Meta:
        model = Tag
        fields = ("id", "name", "slug")