from django.urls import reverse


class TestProfile:
    url = reverse("profile")

    def test_get_profile_authenticated(self, api_client, regular_user, user_token):
        resp = api_client.get(self.url, **{"HTTP_AUTHORIZATION": f"Bearer {user_token}"})
        assert resp.status_code == 200
        assert resp.data["email"] == regular_user.email
        assert resp.data["full_name"] == regular_user.full_name

    def test_get_profile_unauthorized(self, api_client):
        resp = api_client.get(self.url)
        assert resp.status_code == 401

    def test_get_profile_inactive_user(self, api_client, inactive_token):
        resp = api_client.get(self.url, **{"HTTP_AUTHORIZATION": f"Bearer {inactive_token}"})
        assert resp.status_code == 401

    def test_update_profile_patch(self, api_client, regular_user, user_token):
        resp = api_client.patch(self.url, {"full_name": "Updated Name"}, format="json",
                                **{"HTTP_AUTHORIZATION": f"Bearer {user_token}"})
        assert resp.status_code == 200
        assert resp.data["full_name"] == "Updated Name"

    def test_update_profile_put(self, api_client, regular_user, user_token):
        resp = api_client.put(self.url, {"full_name": "Put Name", "email": "newemail@test.com"}, format="json",
                              **{"HTTP_AUTHORIZATION": f"Bearer {user_token}"})
        assert resp.status_code == 200
        assert resp.data["full_name"] == "Put Name"

    def test_update_email_duplicate(self, api_client, admin_user, regular_user, user_token):
        resp = api_client.patch(self.url, {"email": "admin@test.com"}, format="json",
                                **{"HTTP_AUTHORIZATION": f"Bearer {user_token}"})
        assert resp.status_code == 400


class TestDeleteAccount:
    url = reverse("profile-delete")

    def test_delete_account(self, api_client, regular_user, user_token):
        resp = api_client.post(self.url, **{"HTTP_AUTHORIZATION": f"Bearer {user_token}"})
        assert resp.status_code == 200
        regular_user.refresh_from_db()
        assert regular_user.is_active is False

    def test_delete_unauthorized(self, api_client):
        resp = api_client.post(self.url)
        assert resp.status_code == 401

    def test_deleted_user_cannot_access(self, api_client, regular_user, user_token):
        api_client.post(self.url, **{"HTTP_AUTHORIZATION": f"Bearer {user_token}"})
        resp = api_client.get(reverse("profile"), **{"HTTP_AUTHORIZATION": f"Bearer {user_token}"})
        assert resp.status_code == 401
