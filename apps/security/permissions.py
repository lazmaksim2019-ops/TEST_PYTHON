from rest_framework.permissions import BasePermission
from rest_framework.exceptions import PermissionDenied

from apps.rbac.models import AccessRules, BusinessElement


METHOD_TO_ACTION = {
    "GET": "read",
    "POST": "create",
    "PUT": "update",
    "PATCH": "update",
    "DELETE": "delete",
}

ACTION_TO_FLAG = {
    "read": "can_read",
    "create": "can_create",
    "update": "can_update",
    "delete": "can_delete",
}

ACTION_TO_ALL_FLAG = {
    "read": "can_read_all",
    "create": None,
    "update": None,
    "delete": None,
}


class IsAdminRole(BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if not request.user.role or request.user.role.name != "admin":
            return False
        return True


class RBACPermission(BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        business_element_name = getattr(view, "business_element_name", None)
        if not business_element_name:
            return True

        action = METHOD_TO_ACTION.get(request.method)
        if not action:
            return False

        flag_name = ACTION_TO_FLAG.get(action)
        if not flag_name:
            return False

        try:
            element = BusinessElement.objects.get(name=business_element_name)
            rule = AccessRules.objects.get(
                role=request.user.role,
                element=element,
            )
        except (BusinessElement.DoesNotExist, AccessRules.DoesNotExist):
            return False

        if not getattr(rule, flag_name, False):
            return False

        request._rbac_rule = rule
        request._rbac_action = action

        return True

    def has_object_permission(self, request, view, obj):
        action = getattr(request, "_rbac_action", None)
        rule = getattr(request, "_rbac_rule", None)

        if not action or not rule:
            return False

        all_flag_name = ACTION_TO_ALL_FLAG.get(action)
        if all_flag_name:
            if getattr(rule, all_flag_name, False):
                return True
        else:
            if getattr(rule, "can_read_all", False):
                return True

        owner_id = getattr(obj, "owner_id", None)
        if owner_id is not None and owner_id == request.user.id:
            return True

        return False
