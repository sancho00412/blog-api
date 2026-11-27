# Django REST Framework modules
from rest_framework.routers import SimpleRouter

# Django modules
from django.urls import URLPattern

# Project modules
from apps.blog.views import CategoryViewSet, TagViewSet, PostViewSet

router = SimpleRouter(trailing_slash=False)
router.register("categories", CategoryViewSet, basename="categories")
router.register("tags", TagViewSet, basename="tags")
router.register("posts", PostViewSet, basename="posts")

urlpatterns: list[URLPattern] = router.urls
