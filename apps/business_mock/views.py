from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.security.authentication import CustomJWTAuthentication
from apps.security.permissions import RBACPermission


FAKE_ORDERS = [
    {"id": 1, "name": "Заказ 1", "owner_id": 1},
    {"id": 2, "name": "Заказ 2", "owner_id": 2},
]

FAKE_PRODUCTS = [
    {"id": 1, "name": "Товар 1"},
    {"id": 2, "name": "Товар 2"},
]


class OrderListView(APIView):
    authentication_classes = [CustomJWTAuthentication]
    permission_classes = [RBACPermission]
    business_element_name = "orders"

    def get(self, request: Request) -> Response:
        return Response(FAKE_ORDERS)

    def post(self, request: Request) -> Response:
        return Response({"detail": "Order created"}, status=status.HTTP_201_CREATED)

    def delete(self, request: Request, id: int) -> Response:
        obj = self._get_order(id)
        if obj is None:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
        self.check_object_permissions(request, obj)
        return Response({"detail": "Order deleted"})

    @staticmethod
    def _get_order(pk: int) -> dict | None:
        for order in FAKE_ORDERS:
            if order["id"] == pk:
                return order
        return None


class ProductListView(APIView):
    authentication_classes = [CustomJWTAuthentication]
    permission_classes = [RBACPermission]
    business_element_name = "products"

    def get(self, request: Request) -> Response:
        return Response(FAKE_PRODUCTS)
