from django.urls import path

from .views import (
    CompletedOrderCountView,
    OrderCountView,
    OrderDetailView,
    OrdersListView,
)

urlpatterns = [
    path("orders/", OrdersListView.as_view()),
    path("orders/<int:id>/", OrderDetailView.as_view()),
    path(
        "order-count/<int:business_user_id>/",
        OrderCountView.as_view(),
    ),
    path(
        "completed-order-count/<int:business_user_id>/",
        CompletedOrderCountView.as_view(),
    ),
]
