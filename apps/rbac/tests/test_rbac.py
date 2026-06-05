from django.urls import reverse


class TestOrdersAccess:
    list_url = reverse("orders-list")

    def test_admin_can_create(self, api_client, admin_token):
        resp = api_client.post(self.list_url, {}, format="json",
                               **{"HTTP_AUTHORIZATION": f"Bearer {admin_token}"})
        assert resp.status_code == 201

    def test_manager_cannot_create(self, api_client, manager_token):
        resp = api_client.post(self.list_url, {}, format="json",
                               **{"HTTP_AUTHORIZATION": f"Bearer {manager_token}"})
        assert resp.status_code == 403

    def test_user_cannot_create(self, api_client, user_token):
        resp = api_client.post(self.list_url, {}, format="json",
                               **{"HTTP_AUTHORIZATION": f"Bearer {user_token}"})
        assert resp.status_code == 403

    def test_guest_cannot_read(self, api_client, guest_token):
        resp = api_client.get(self.list_url, **{"HTTP_AUTHORIZATION": f"Bearer {guest_token}"})
        assert resp.status_code == 403

    def test_manager_can_read(self, api_client, manager_token):
        resp = api_client.get(self.list_url, **{"HTTP_AUTHORIZATION": f"Bearer {manager_token}"})
        assert resp.status_code == 200

    def test_unauthorized_gets_401(self, api_client):
        resp = api_client.get(self.list_url)
        assert resp.status_code == 401


class TestProductsAccess:
    list_url = reverse("products-list")

    def test_admin_can_read(self, api_client, admin_token):
        resp = api_client.get(self.list_url, **{"HTTP_AUTHORIZATION": f"Bearer {admin_token}"})
        assert resp.status_code == 200

    def test_guest_cannot_read(self, api_client, guest_token):
        resp = api_client.get(self.list_url, **{"HTTP_AUTHORIZATION": f"Bearer {guest_token}"})
        assert resp.status_code == 403

    def test_user_can_read(self, api_client, user_token):
        resp = api_client.get(self.list_url, **{"HTTP_AUTHORIZATION": f"Bearer {user_token}"})
        assert resp.status_code == 200


class TestObjectPermission:
    def test_owner_can_delete(self, api_client, admin_user, admin_token):
        url = reverse("orders-detail", kwargs={"pk": 1})
        resp = api_client.delete(url, **{"HTTP_AUTHORIZATION": f"Bearer {admin_token}"})
        assert resp.status_code == 200

    def test_non_owner_cannot_delete(self, api_client, regular_user, user_token):
        url = reverse("orders-detail", kwargs={"pk": 1})
        resp = api_client.delete(url, **{"HTTP_AUTHORIZATION": f"Bearer {user_token}"})
        assert resp.status_code == 403


class TestAdminRulesAPI:
    list_url = reverse("access-rules-list")

    def test_admin_can_list_rules(self, api_client, admin_token):
        resp = api_client.get(self.list_url, **{"HTTP_AUTHORIZATION": f"Bearer {admin_token}"})
        assert resp.status_code == 200

    def test_manager_cannot_list_rules(self, api_client, manager_token):
        resp = api_client.get(self.list_url, **{"HTTP_AUTHORIZATION": f"Bearer {manager_token}"})
        assert resp.status_code == 403

    def test_admin_can_create_rule(self, api_client, admin_token, guest_role):
        from apps.rbac.models import BusinessElement
        new_element = BusinessElement.objects.create(name="reports")
        data = {"role": guest_role.pk, "element": new_element.pk,
                "can_read": True, "can_create": False, "can_update": False,
                "can_delete": False, "can_read_all": False}
        resp = api_client.post(self.list_url, data, format="json",
                               **{"HTTP_AUTHORIZATION": f"Bearer {admin_token}"})
        assert resp.status_code == 201

    def test_unauthorized_cannot_access_rules(self, api_client):
        resp = api_client.get(self.list_url)
        assert resp.status_code == 401
