from datetime import UTC, datetime, timedelta

import jwt
import pytest
from django.conf import settings

from apps.security.authentication import CustomJWTAuthentication
from apps.security.models import TokenBlacklist
from apps.security.services import decode_jwt_token, generate_jwt_token


class TestCustomJWTAuthentication:
    def test_no_auth_header(self, rf):
        request = rf.get("/api/me/")
        with pytest.raises(Exception):
            CustomJWTAuthentication().authenticate(request)

    def test_invalid_token(self, rf):
        request = rf.get("/api/me/", HTTP_AUTHORIZATION="Bearer invalidtoken123")
        with pytest.raises(Exception):
            CustomJWTAuthentication().authenticate(request)

    def test_expired_token(self, rf, regular_user):
        payload = {"user_id": regular_user.pk, "role_id": regular_user.role_id, "exp": 0}
        expired_token = jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
        request = rf.get("/api/me/", HTTP_AUTHORIZATION=f"Bearer {expired_token}")
        with pytest.raises(Exception, match="expired"):
            CustomJWTAuthentication().authenticate(request)

    def test_inactive_user(self, rf, inactive_user):
        token = generate_jwt_token(user_id=inactive_user.pk, role_id=inactive_user.role_id)
        request = rf.get("/api/me/", HTTP_AUTHORIZATION=f"Bearer {token}")
        with pytest.raises(Exception, match="disabled"):
            CustomJWTAuthentication().authenticate(request)

    def test_nonexistent_user(self, rf):
        token = generate_jwt_token(user_id=99999, role_id=None)
        request = rf.get("/api/me/", HTTP_AUTHORIZATION=f"Bearer {token}")
        with pytest.raises(Exception, match="not found"):
            CustomJWTAuthentication().authenticate(request)

    def test_blacklisted_token(self, rf, regular_user):
        token = generate_jwt_token(user_id=regular_user.pk, role_id=regular_user.role_id)
        payload = decode_jwt_token(token)
        TokenBlacklist.objects.create(
            jti=payload["jti"],
            token=token,
            expires_at=datetime.now(UTC) + timedelta(hours=1),
        )
        request = rf.get("/api/me/", HTTP_AUTHORIZATION=f"Bearer {token}")
        with pytest.raises(Exception, match="revoked"):
            CustomJWTAuthentication().authenticate(request)

    def test_successful_auth(self, rf, regular_user):
        token = generate_jwt_token(user_id=regular_user.pk, role_id=regular_user.role_id)
        request = rf.get("/api/me/", HTTP_AUTHORIZATION=f"Bearer {token}")
        user, payload = CustomJWTAuthentication().authenticate(request)
        assert user.pk == regular_user.pk
        assert payload["user_id"] == regular_user.pk
        assert "jti" in payload
