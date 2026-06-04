from rest_framework.viewsets import ModelViewSet

from apps.rbac.models import AccessRules
from apps.rbac.serializers import AccessRulesSerializer
from apps.security.permissions import IsAdminRole


class AccessRulesViewSet(ModelViewSet):
    queryset = AccessRules.objects.select_related("role", "element").all()
    serializer_class = AccessRulesSerializer
    permission_classes = [IsAdminRole]
