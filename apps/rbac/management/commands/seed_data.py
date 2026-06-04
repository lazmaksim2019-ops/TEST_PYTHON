from django.core.management.base import BaseCommand
from django.db import transaction

from apps.rbac.models import AccessRules, BusinessElement, Role
from apps.users.models import CustomUser


class Command(BaseCommand):
    help = "Seed the database with initial roles, business elements, access rules, and test users."

    ROLES = ["admin", "manager", "user", "guest"]
    ELEMENTS = ["orders", "products", "access_rules"]

    ACCESS_MATRIX: dict[str, dict[str, dict[str, bool]]] = {
        "admin": {
            "orders": {
                "can_create": True,
                "can_read": True,
                "can_read_all": True,
                "can_update": True,
                "can_delete": True,
            },
            "products": {
                "can_create": True,
                "can_read": True,
                "can_read_all": True,
                "can_update": True,
                "can_delete": True,
            },
            "access_rules": {
                "can_create": True,
                "can_read": True,
                "can_read_all": True,
                "can_update": True,
                "can_delete": True,
            },
        },
        "manager": {
            "orders": {
                "can_create": False,
                "can_read": True,
                "can_read_all": True,
                "can_update": False,
                "can_delete": False,
            },
            "products": {
                "can_create": False,
                "can_read": True,
                "can_read_all": True,
                "can_update": False,
                "can_delete": False,
            },
            "access_rules": {
                "can_create": False,
                "can_read": False,
                "can_read_all": False,
                "can_update": False,
                "can_delete": False,
            },
        },
        "user": {
            "orders": {
                "can_create": False,
                "can_read": True,
                "can_read_all": False,
                "can_update": True,
                "can_delete": False,
            },
            "products": {
                "can_create": False,
                "can_read": True,
                "can_read_all": False,
                "can_update": False,
                "can_delete": False,
            },
            "access_rules": {
                "can_create": False,
                "can_read": False,
                "can_read_all": False,
                "can_update": False,
                "can_delete": False,
            },
        },
        "guest": {
            "orders": {
                "can_create": False,
                "can_read": False,
                "can_read_all": False,
                "can_update": False,
                "can_delete": False,
            },
            "products": {
                "can_create": False,
                "can_read": False,
                "can_read_all": False,
                "can_update": False,
                "can_delete": False,
            },
            "access_rules": {
                "can_create": False,
                "can_read": False,
                "can_read_all": False,
                "can_update": False,
                "can_delete": False,
            },
        },
    }

    TEST_USERS: list[dict] = [
        {"email": "admin@test.com", "password": "admin123", "full_name": "Admin User", "role": "admin"},
        {"email": "manager@test.com", "password": "manager123", "full_name": "Manager User", "role": "manager"},
        {"email": "user@test.com", "password": "user123", "full_name": "Regular User", "role": "user"},
    ]

    @transaction.atomic
    def handle(self, *args, **options) -> None:
        self._seed_roles()
        self._seed_elements()
        self._seed_access_rules()
        self._seed_users()
        self.stdout.write(self.style.SUCCESS("All seed data created successfully."))

    def _seed_roles(self) -> None:
        for name in self.ROLES:
            Role.objects.get_or_create(name=name)
        self.stdout.write(self.style.SUCCESS(f"Roles created: {', '.join(self.ROLES)}"))

    def _seed_elements(self) -> None:
        for name in self.ELEMENTS:
            BusinessElement.objects.get_or_create(name=name)
        self.stdout.write(self.style.SUCCESS(f"Business elements created: {', '.join(self.ELEMENTS)}"))

    def _seed_access_rules(self) -> None:
        count = 0
        for role_name, elements in self.ACCESS_MATRIX.items():
            role = Role.objects.get(name=role_name)
            for element_name, flags in elements.items():
                element = BusinessElement.objects.get(name=element_name)
                _, created = AccessRules.objects.get_or_create(
                    role=role,
                    element=element,
                    defaults=flags,
                )
                if created:
                    count += 1
        self.stdout.write(self.style.SUCCESS(f"Access rules created: {count}"))

    def _seed_users(self) -> None:
        count = 0
        for data in self.TEST_USERS:
            role = Role.objects.get(name=data["role"])
            _, created = CustomUser.objects.get_or_create(
                email=data["email"],
                defaults={
                    "full_name": data["full_name"],
                    "role": role,
                },
            )
            if created:
                user = CustomUser.objects.get(email=data["email"])
                user.set_password(data["password"])
                user.save(update_fields=["password"])
                count += 1
        self.stdout.write(self.style.SUCCESS(f"Test users created: {count}"))
