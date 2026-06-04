from datetime import datetime, timedelta, timezone

import jwt
from django.conf import settings
from rest_framework.exceptions import AuthenticationFailed


def generate_jwt_token(user_id: int, role_id: int | None) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "user_id": user_id,
        "role_id": role_id,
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
