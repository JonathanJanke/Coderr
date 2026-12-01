from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.authentication import TokenAuthentication
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from reviews_app.models import Review

from .permissions import IsCustomerUser, IsReviewOwner
from .serializers import ReviewSerializer


class ReviewsListView(APIView):
    """Handle reviews list API requests."""
    authentication_classes = [TokenAuthentication]

    def get_permissions(self):
        """Return the permissions for the current action."""
        if self.request.method == "POST":
            return [IsAuthenticated(), IsCustomerUser()]
        return [IsAuthenticated()]

    def get_queryset(self):
        """Return the queryset for the current request."""
        queryset = Review.objects.select_related(
            "business_user",
            "reviewer",
        )

        filters = {}
        for query_parameter, model_field in (
            ("business_user_id", "business_user_id"),
            ("reviewer_id", "reviewer_id"),
        ):
            value = self.request.query_params.get(query_parameter)
            if value is not None:
                try:
                    filters[model_field] = int(value)
                except ValueError:
                    raise ValidationError(
                        {query_parameter: "Must be an integer."}
                    )
        queryset = queryset.filter(**filters)

        ordering = self.request.query_params.get("ordering")
        if ordering:
            ordering_field = ordering.removeprefix("-")
            if ordering_field not in {"updated_at", "rating"}:
                raise ValidationError(
                    {"ordering": "Use updated_at or rating."}
                )
            queryset = queryset.order_by(ordering, "id")

        return queryset

    def get(self, request):
        """Handle a GET request."""
        serializer = ReviewSerializer(
            self.get_queryset(),
            many=True,
            context={"request": request},
        )
        return Response(serializer.data)

    def post(self, request):
        """Handle a POST request."""
        serializer = ReviewSerializer(
            data=request.data,
            context={"request": request},
        )
        serializer.is_valid(raise_exception=True)
        review = serializer.save(reviewer=request.user)
        return Response(
            ReviewSerializer(review, context={"request": request}).data,
            status=status.HTTP_201_CREATED,
        )


class ReviewDetailView(APIView):
    """Handle review detail API requests."""
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated, IsReviewOwner]

    def get_object(self, id):
        """Return the requested object."""
        return get_object_or_404(Review, id=id)

    def patch(self, request, id):
        """Handle a PATCH request."""
        review = self.get_object(id)
        self.check_object_permissions(request, review)
        serializer = ReviewSerializer(
            review,
            data=request.data,
            partial=True,
            context={"request": request},
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            ReviewSerializer(review, context={"request": request}).data
        )

    def delete(self, request, id):
        """Delete the requested resource."""
        review = self.get_object(id)
        self.check_object_permissions(request, review)
        review.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
