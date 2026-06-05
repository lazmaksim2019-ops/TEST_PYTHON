from datetime import UTC, datetime

from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.security.models import TokenBlacklist
from apps.security.services import generate_jwt_token
from apps.users.serializers import (
    LoginSerializer,
    ProfileUpdateSerializer,
    RegisterSerializer,
)


class RegisterView(APIView):
    authentication_classes: list = []
    permission_classes = [AllowAny]

    def post(self, request: Request) -> Response:
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        token = generate_jwt_token(
            user_id=user.pk,
            role_id=user.role_id,
        )

        return Response(
            {
                "token": token,
                "user_id": user.pk,
                "email": user.email,
                "role": user.role.name if user.role else None,
            },
            status=status.HTTP_201_CREATED,
        )


class ProfileView(APIView):
    def get(self, request: Request) -> Response:
        user = request.user
        return Response(
            {
                "id": user.pk,
                "email": user.email,
                "full_name": user.full_name,
                "role": user.role.name if user.role else None,
                "is_active": user.is_active,
            }
        )

    def put(self, request: Request) -> Response:
        return self._partial_update(request, partial=False)

    def patch(self, request: Request) -> Response:
        return self._partial_update(request, partial=True)

    def _partial_update(self, request: Request, partial: bool) -> Response:
        serializer = ProfileUpdateSerializer(
            instance=request.user,
            data=request.data,
            partial=partial,
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        user = serializer.instance
        return Response(
            {
                "id": user.pk,
                "email": user.email,
                "full_name": user.full_name,
                "role": user.role.name if user.role else None,
                "is_active": user.is_active,
            }
        )


class DeleteAccountView(APIView):
    def post(self, request: Request) -> Response:
        user = request.user
        user.is_active = False
        user.save()
        return Response(
            {"detail": "Account deactivated successfully."},
            status=status.HTTP_200_OK,
        )


class LogoutView(APIView):
    def post(self, request: Request) -> Response:
        payload = getattr(request, "auth", None)
        if payload and isinstance(payload, dict):
            jti = payload.get("jti")
            exp = payload.get("exp")
            if jti and exp:
                raw_token = request.META.get("HTTP_AUTHORIZATION", "").removeprefix("Bearer ")
                TokenBlacklist.objects.get_or_create(
                    jti=jti,
                    defaults={
                        "token": raw_token,
                        "expires_at": datetime.fromtimestamp(exp, tz=UTC),
                    },
                )

        return Response({"detail": "Successfully logged out."}, status=status.HTTP_200_OK)


class LoginView(APIView):
    authentication_classes: list = []
    permission_classes = [AllowAny]

    def post(self, request: Request) -> Response:
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]

        token = generate_jwt_token(
            user_id=user.pk,
            role_id=user.role_id,
        )

        return Response(
            {
                "token": token,
                "user_id": user.pk,
                "email": user.email,
                "role": user.role.name if user.role else None,
            },
            status=status.HTTP_200_OK,
        )
