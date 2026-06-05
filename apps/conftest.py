import pytest

from apps.factories import (
    AccessRulesFactory,
    BusinessElementFactory,
    CustomUserFactory,
    RoleFactory,
)
from apps.security.services import generate_jwt_token


@pytest.fixture
def admin_role():
    return RoleFactory(name="admin")


@pytest.fixture
def manager_role():
    return RoleFactory(name="manager")


@pytest.fixture
def user_role():
    return RoleFactory(name="user")


@pytest.fixture
def guest_role():
    return RoleFactory(name="guest")


@pytest.fixture
def admin_user(admin_role):
    return CustomUserFactory(email="admin@test.com", role=admin_role)


@pytest.fixture
def manager_user(manager_role):
    return CustomUserFactory(email="manager@test.com", role=manager_role)


@pytest.fixture
def regular_user(user_role):
    return CustomUserFactory(email="user@test.com", role=user_role)


@pytest.fixture
def guest_user(guest_role):
    return CustomUserFactory(email="guest@test.com", role=guest_role)


@pytest.fixture
def inactive_user(user_role):
    return CustomUserFactory(email="inactive@test.com", role=user_role, is_active=False)


@pytest.fixture
def orders_element():
    return BusinessElementFactory(name="orders")


@pytest.fixture
def products_element():
    return BusinessElementFactory(name="products")


@pytest.fixture
def access_rules_element():
    return BusinessElementFactory(name="access_rules")


@pytest.fixture
def admin_token(admin_user):
    return generate_jwt_token(user_id=admin_user.pk, role_id=admin_user.role_id)


@pytest.fixture
def manager_token(manager_user):
    return generate_jwt_token(user_id=manager_user.pk, role_id=manager_user.role_id)


@pytest.fixture
def user_token(regular_user):
    return generate_jwt_token(user_id=regular_user.pk, role_id=regular_user.role_id)


@pytest.fixture
def guest_token(guest_user):
    return generate_jwt_token(user_id=guest_user.pk, role_id=guest_user.role_id)


@pytest.fixture
def inactive_token(inactive_user):
    return generate_jwt_token(user_id=inactive_user.pk, role_id=inactive_user.role_id)


@pytest.fixture(autouse=True)
def _setup_rbac(
    admin_role,
    manager_role,
    user_role,
    guest_role,
    orders_element,
    products_element,
    access_rules_element,
):
    matrix = {
        "admin": {
            "orders": dict(can_create=True, can_read=True, can_read_all=True, can_update=True, can_delete=True),
            "products": dict(can_create=True, can_read=True, can_read_all=True, can_update=True, can_delete=True),
            "access_rules": dict(can_create=True, can_read=True, can_read_all=True, can_update=True, can_delete=True),
        },
        "manager": {
            "orders": dict(can_create=False, can_read=True, can_read_all=True, can_update=False, can_delete=False),
            "products": dict(can_create=False, can_read=True, can_read_all=True, can_update=False, can_delete=False),
            "access_rules": dict(can_create=False, can_read=False, can_read_all=False, can_update=False, can_delete=False),
        },
        "user": {
            "orders": dict(can_create=False, can_read=True, can_read_all=False, can_update=True, can_delete=False),
            "products": dict(can_create=False, can_read=True, can_read_all=False, can_update=False, can_delete=False),
            "access_rules": dict(can_create=False, can_read=False, can_read_all=False, can_update=False, can_delete=False),
        },
        "guest": {
            "orders": dict(can_create=False, can_read=False, can_read_all=False, can_update=False, can_delete=False),
            "products": dict(can_create=False, can_read=False, can_read_all=False, can_update=False, can_delete=False),
            "access_rules": dict(can_create=False, can_read=False, can_read_all=False, can_update=False, can_delete=False),
        },
    }

    for role, elements in matrix.items():
        role_obj = {"admin": admin_role, "manager": manager_role, "user": user_role, "guest": guest_role}[role]
        for element_name, flags in elements.items():
            element_obj = {
                "orders": orders_element,
                "products": products_element,
                "access_rules": access_rules_element,
            }[element_name]
            AccessRulesFactory(role=role_obj, element=element_obj, **flags)


@pytest.fixture
def api_client():
    from rest_framework.test import APIClient
    return APIClient()


def auth_header(token):
    return {"HTTP_AUTHORIZATION": f"Bearer {token}"}
