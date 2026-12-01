from decimal import Decimal, InvalidOperation

from django.db.models import Min, Q
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.authentication import TokenAuthentication
from rest_framework.exceptions import ValidationError
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from offers_app.models import Offer, OfferDetail

from .permissions import IsBusinessUser, IsOfferOwner
from .serializers import (
    OfferDetailSerializer,
    OfferListSerializer,
    OfferSerializer,
)


class OfferPagination(PageNumberPagination):
    """Paginate offer results."""
    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 100


class OffersListView(APIView):
    """Handle offers list API requests."""
    authentication_classes = [TokenAuthentication]

    def get_permissions(self):
        """Return the permissions for the current action."""
        if self.request.method == "POST":
            return [IsAuthenticated(), IsBusinessUser()]
        return [AllowAny()]

    def get_queryset(self):
        """Return the queryset for the current request."""
        queryset = (
            Offer.objects.select_related("user")
            .prefetch_related("details")
            .annotate(
                min_price=Min("details__price"),
                min_delivery_time=Min("details__delivery_time_in_days"),
            )
        )

        creator_id = self.request.query_params.get("creator_id")
        if creator_id is not None:
            try:
                queryset = queryset.filter(user_id=int(creator_id))
            except ValueError:
                raise ValidationError({"creator_id": "Must be an integer."})

        min_price = self.request.query_params.get("min_price")
        if min_price is not None:
            try:
                queryset = queryset.filter(min_price__gte=Decimal(min_price))
            except InvalidOperation:
                raise ValidationError({"min_price": "Must be a number."})

        max_delivery_time = self.request.query_params.get("max_delivery_time")
        if max_delivery_time is not None:
            try:
                queryset = queryset.filter(
                    min_delivery_time__lte=int(max_delivery_time)
                )
            except ValueError:
                raise ValidationError(
                    {"max_delivery_time": "Must be an integer."}
                )

        search = self.request.query_params.get("search")
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search)
                | Q(description__icontains=search)
            )

        ordering = self.request.query_params.get("ordering")
        if ordering:
            ordering_field = ordering.removeprefix("-")
            if ordering_field not in {"updated_at", "min_price"}:
                raise ValidationError(
                    {"ordering": "Use updated_at or min_price."}
                )
            queryset = queryset.order_by(ordering)
        else:
            queryset = queryset.order_by("-updated_at", "id")

        return queryset

    def get(self, request):
        """Handle a GET request."""
        paginator = OfferPagination()
        page = paginator.paginate_queryset(self.get_queryset(), request)
        serializer = OfferListSerializer(
            page,
            many=True,
            context={"request": request},
        )
        return paginator.get_paginated_response(serializer.data)

    def post(self, request):
        """Handle a POST request."""
        serializer = OfferSerializer(
            data=request.data,
            context={"request": request},
        )
        serializer.is_valid(raise_exception=True)
        offer = serializer.save(user=request.user)
        return Response(
            OfferSerializer(offer, context={"request": request}).data,
            status=status.HTTP_201_CREATED,
        )


class OfferDetailView(APIView):
    """Handle offer detail API requests."""
    authentication_classes = [TokenAuthentication]

    def get_permissions(self):
        """Return the permissions for the current action."""
        permissions = [IsAuthenticated()]
        if self.request.method in {"PATCH", "DELETE"}:
            permissions.append(IsOfferOwner())
        return permissions

    def get_object(self, id):
        """Return the requested object."""
        return get_object_or_404(
            Offer.objects.select_related("user").prefetch_related("details"),
            id=id,
        )

    def get(self, request, id):
        """Handle a GET request."""
        offer = self.get_object(id)
        return Response(
            OfferSerializer(offer, context={"request": request}).data
        )

    def patch(self, request, id):
        """Handle a PATCH request."""
        offer = self.get_object(id)
        self.check_object_permissions(request, offer)
        serializer = OfferSerializer(
            offer,
            data=request.data,
            partial=True,
            context={"request": request},
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        offer.refresh_from_db()
        return Response(
            OfferSerializer(offer, context={"request": request}).data
        )

    def delete(self, request, id):
        """Delete the requested resource."""
        offer = self.get_object(id)
        self.check_object_permissions(request, offer)
        offer.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class OfferDetailItemView(APIView):
    """Handle offer detail item API requests."""
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request, id):
        """Handle a GET request."""
        detail = get_object_or_404(
            OfferDetail.objects.select_related("offer"),
            id=id,
        )
        return Response(OfferDetailSerializer(detail).data)
