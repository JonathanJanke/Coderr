from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.authentication import TokenAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from offers_app.models import OfferDetail
from orders_app.models import Order
from users_app.models import User

from .permissions import IsCustomerUser, IsOrderBusinessUser
from .serializers import (
    OrderCreateSerializer,
    OrderSerializer,
    OrderStatusSerializer,
)


class OrdersListView(APIView):
    """Handle orders list API requests."""
    authentication_classes = [TokenAuthentication]

    def get_permissions(self):
        """Return the permissions for the current action."""
        if self.request.method == "POST":
            return [IsAuthenticated(), IsCustomerUser()]
        return [IsAuthenticated()]

    def get(self, request):
        """Handle a GET request."""
        orders = Order.objects.filter(
            Q(customer_user=request.user) | Q(business_user=request.user)
        )
        return Response(OrderSerializer(orders, many=True).data)

    def post(self, request):
        """Handle a POST request."""
        request_serializer = OrderCreateSerializer(data=request.data)
        request_serializer.is_valid(raise_exception=True)
        detail = get_object_or_404(
            OfferDetail.objects.select_related("offer__user"),
            id=request_serializer.validated_data["offer_detail_id"],
        )
        order = Order.objects.create(
            customer_user=request.user,
            business_user=detail.offer.user,
            offer_detail=detail,
            title=detail.title,
            revisions=detail.revisions,
            delivery_time_in_days=detail.delivery_time_in_days,
            price=detail.price,
            features=detail.features,
            offer_type=detail.offer_type,
        )
        return Response(
            OrderSerializer(order).data,
            status=status.HTTP_201_CREATED,
        )


class OrderDetailView(APIView):
    """Handle order detail API requests."""
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated, IsOrderBusinessUser]

    def patch(self, request, id):
        """Handle a PATCH request."""
        order = get_object_or_404(Order, id=id)
        self.check_object_permissions(request, order)
        serializer = OrderStatusSerializer(
            order,
            data=request.data,
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(OrderSerializer(order).data)


class OrderCountView(APIView):
    """Handle order count API requests."""
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]
    order_status = Order.Status.IN_PROGRESS
    response_key = "order_count"

    def get(self, request, business_user_id):
        """Handle a GET request."""
        business_user = get_object_or_404(
            User,
            id=business_user_id,
            type="business",
        )
        count = Order.objects.filter(
            business_user=business_user,
            status=self.order_status,
        ).count()
        return Response({self.response_key: count})


class CompletedOrderCountView(OrderCountView):
    """Handle completed order count API requests."""
    order_status = Order.Status.COMPLETED
    response_key = "completed_order_count"
