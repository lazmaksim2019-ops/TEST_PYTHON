from django.urls import path

from apps.business_mock.views import OrderListView, ProductListView

urlpatterns = [
    path("orders/", OrderListView.as_view(), name="orders-list"),
    path("orders/<int:id>/", OrderListView.as_view(), name="orders-detail"),
    path("products/", ProductListView.as_view(), name="products-list"),
]
