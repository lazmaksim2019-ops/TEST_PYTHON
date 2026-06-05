import factory
from django.contrib.auth.hashers import make_password

from apps.rbac.models import AccessRules, BusinessElement, Role
from apps.users.models import CustomUser


class RoleFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Role
        django_get_or_create = ("name",)

    name = "user"


class BusinessElementFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = BusinessElement
        django_get_or_create = ("name",)

    name = factory.Sequence(lambda n: f"element_{n}")


class AccessRulesFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = AccessRules

    role = factory.SubFactory(RoleFactory)
    element = factory.SubFactory(BusinessElementFactory)
    can_create = False
    can_read = True
    can_read_all = False
    can_update = False
    can_delete = False


class CustomUserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = CustomUser

    email = factory.Sequence(lambda n: f"user{n}@test.com")
    full_name = factory.Sequence(lambda n: f"User {n}")
    password = make_password("testpass123")
    is_active = True
    role = None
