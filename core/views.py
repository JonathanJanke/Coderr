from django.db.models import Avg
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from offers_app.models import Offer
from reviews_app.models import Review
from users_app.models import User


class BaseInfoView(APIView):
    """Return public aggregate platform statistics."""

    permission_classes = [AllowAny]

    def get(self, request):
        """Calculate review and marketplace totals."""
        review_aggregate = Review.objects.aggregate(
            average_rating=Avg("rating")
        )
        return Response(
            {
                "review_count": Review.objects.count(),
                "average_rating": round(
                    review_aggregate["average_rating"] or 0,
                    1,
                ),
                "business_profile_count": User.objects.filter(
                    type="business"
                ).count(),
                "offer_count": Offer.objects.count(),
            }
        )
