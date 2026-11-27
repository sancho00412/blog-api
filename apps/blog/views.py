#Django REST Framework modules
from rest_framework.viewsets import ViewSet

#Project modules
from apps.blog.constants import CACHE_TIMEOUT, CATEGORIES_CACHE_KEY, TAGS_CACHES_KEY
from apps.blog.mixins import CachedListMixin
from apps.blog.models import Category, Tag
from apps.blog.serializers import CategorySerializer, TagSerializer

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