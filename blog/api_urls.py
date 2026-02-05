from rest_framework.routers import DefaultRouter
from .api import PostViewSet, CategoryViewSet

router = DefaultRouter()
router.register(r"posts", PostViewSet)
router.register(r"categories", CategoryViewSet)

urlpatterns = router.urls
