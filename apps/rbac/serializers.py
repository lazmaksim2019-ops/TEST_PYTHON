from rest_framework import serializers

from apps.rbac.models import AccessRules


class AccessRulesSerializer(serializers.ModelSerializer):
    class Meta:
        model = AccessRules
        fields = [
            "id",
            "role",
            "element",
            "can_create",
            "can_read",
            "can_read_all",
            "can_update",
            "can_delete",
        ]

    def validate(self, attrs):
        role = attrs.get("role", getattr(self.instance, "role", None))
        element = attrs.get("element", getattr(self.instance, "element", None))

        if role and element:
            qs = AccessRules.objects.filter(role=role, element=element)
            if self.instance:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise serializers.ValidationError(
                    "A rule for this role and element combination already exists."
                )

        return attrs
