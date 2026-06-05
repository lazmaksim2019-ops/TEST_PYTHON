import uuid
from datetime import UTC, datetime, timedelta

import jwt
from django.conf import settings
from rest_framework.exceptions import AuthenticationFailed


def generate_jwt_token(user_id: int, role_id: int | None) -> str:
    now = datetime.now(UTC)
    jti = str(uuid.uuid4())
    payload = {
        "user_id": user_id,
        "role_id": role_id,
        "jti": jti,
        "exp": now + timedelta(seconds=settings.ACCESS_TOKEN_LIFETIME_SECONDS),
        "iat": now,
    }
    token = jwt.encode(
        payload,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )
    return token


def decode_jwt_token(token: str) -> dict:
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
        )
        return payload
    except jwt.ExpiredSignatureError:
        raise AuthenticationFailed("Token has expired.")
    except jwt.InvalidTokenError:
        raise AuthenticationFailed("Invalid token.")
