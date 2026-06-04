from rest_framework.routers import DefaultRouter

from apps.rbac.views import AccessRulesViewSet

router = DefaultRouter()
router.register(r"rules", AccessRulesViewSet, basename="access-rules")

urlpatterns = router.urls
