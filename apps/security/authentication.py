from rest_framework.authentication import BaseAuthentication, get_authorization_header
from rest_framework.exceptions import AuthenticationFailed

from apps.security.models import TokenBlacklist
from apps.security.services import decode_jwt_token
from apps.users.models import CustomUser


class CustomJWTAuthentication(BaseAuthentication):
    def authenticate_header(self, request):
        return "Bearer"

    def authenticate(self, request):
        auth_header = get_authorization_header(request).split()

        if not auth_header or auth_header[0].lower() != b"bearer":
            raise AuthenticationFailed("Authentication credentials were not provided.")

        if len(auth_header) == 1:
            raise AuthenticationFailed("Invalid token header. No credentials provided.")
        elif len(auth_header) > 2:
            raise AuthenticationFailed("Invalid token header. Token string should not contain spaces.")

        token = auth_header[1].decode("utf-8")
        payload = decode_jwt_token(token)
        user_id = payload.get("user_id")
        jti = payload.get("jti")

        if user_id is None:
            raise AuthenticationFailed("Invalid token payload.")

        if jti and TokenBlacklist.objects.filter(jti=jti).exists():
            raise AuthenticationFailed("Token has been revoked.")

        try:
            user = CustomUser.objects.get(id=user_id)
        except CustomUser.DoesNotExist:
            raise AuthenticationFailed("User not found.")

        if not user.is_active:
            raise AuthenticationFailed("User account is disabled.")

        return (user, payload)
