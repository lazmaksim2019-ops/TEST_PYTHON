from django.urls import reverse


class TestRegister:
    url = reverse("auth-register")

    def test_register_success(self, api_client):
        data = {
            "email": "newuser@test.com",
            "full_name": "New User",
            "password": "StrongPass1!",
            "password_confirm": "StrongPass1!",
        }
        resp = api_client.post(self.url, data, format="json")
        assert resp.status_code == 201
        assert "token" in resp.data
        assert resp.data["email"] == "newuser@test.com"

    def test_register_duplicate_email(self, api_client, regular_user):
        data = {
            "email": "user@test.com",
            "full_name": "Dup User",
            "password": "StrongPass1!",
            "password_confirm": "StrongPass1!",
        }
        resp = api_client.post(self.url, data, format="json")
        assert resp.status_code == 400
        assert "email" in resp.data

    def test_register_password_mismatch(self, api_client):
        data = {
            "email": "mismatch@test.com",
            "full_name": "Mismatch",
            "password": "Pass1234!",
            "password_confirm": "DifferentPass1!",
        }
        resp = api_client.post(self.url, data, format="json")
        assert resp.status_code == 400
        assert "non_field_errors" in resp.data

    def test_register_missing_fields(self, api_client):
        resp = api_client.post(self.url, {}, format="json")
        assert resp.status_code == 400


class TestLogin:
    url = reverse("auth-login")

    def test_login_success(self, api_client, regular_user):
        resp = api_client.post(self.url, {"email": "user@test.com", "password": "testpass123"}, format="json")
        assert resp.status_code == 200
        assert "token" in resp.data

    def test_login_wrong_password(self, api_client, regular_user):
        resp = api_client.post(self.url, {"email": "user@test.com", "password": "wrongpass"}, format="json")
        assert resp.status_code == 400

    def test_login_nonexistent_email(self, api_client):
        resp = api_client.post(self.url, {"email": "nobody@test.com", "password": "pass123"}, format="json")
        assert resp.status_code == 400

    def test_login_inactive_user(self, api_client, inactive_user):
        resp = api_client.post(self.url, {"email": "inactive@test.com", "password": "testpass123"}, format="json")
        assert resp.status_code == 400
        assert "deactivated" in str(resp.data).lower()


class TestLogout:
    url = reverse("auth-logout")

    def test_logout_success(self, api_client, regular_user, user_token):
        resp = api_client.post(self.url, **{"HTTP_AUTHORIZATION": f"Bearer {user_token}"})
        assert resp.status_code == 200
        assert "logged out" in resp.data["detail"].lower()

    def test_logout_unauthorized(self, api_client):
        resp = api_client.post(self.url)
        assert resp.status_code == 401

    def test_blacklisted_token_rejected(self, api_client, regular_user, user_token):
        api_client.post(self.url, **{"HTTP_AUTHORIZATION": f"Bearer {user_token}"})
        resp = api_client.get(reverse("profile"), **{"HTTP_AUTHORIZATION": f"Bearer {user_token}"})
        assert resp.status_code == 401
        assert "revoked" in str(resp.data).lower()
