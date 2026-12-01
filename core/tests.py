from rest_framework import status
from rest_framework.test import APITestCase

from offers_app.models import Offer
from reviews_app.models import Review
from users_app.models import User


class BaseInfoTests(APITestCase):
    """Verify the public aggregate information endpoint."""

    def setUp(self):
        """Create representative platform data."""
        self.business = User.objects.create_user(
            username="business",
            email="business@example.com",
            password="SecurePass123!",
            type="business",
        )
        self.customer = User.objects.create_user(
            username="customer",
            email="customer@example.com",
            password="SecurePass123!",
            type="customer",
        )
        other_customer = User.objects.create_user(
            username="other-customer",
            email="other-customer@example.com",
            password="SecurePass123!",
            type="customer",
        )
        Offer.objects.create(
            user=self.business,
            title="Website",
            description="Professional website.",
        )
        Review.objects.create(
            business_user=self.business,
            reviewer=self.customer,
            rating=4,
            description="Good.",
        )
        Review.objects.create(
            business_user=self.business,
            reviewer=other_customer,
            rating=5,
            description="Great.",
        )

    def test_base_info_returns_public_platform_statistics(self):
        """Return counts and a one-decimal average rating."""
        response = self.client.get("/api/base-info/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["review_count"], 2)
        self.assertEqual(response.data["average_rating"], 4.5)
        self.assertEqual(response.data["business_profile_count"], 1)
        self.assertEqual(response.data["offer_count"], 1)

    def test_base_info_returns_zero_for_empty_review_average(self):
        """Return zero when the platform has no reviews."""
        Review.objects.all().delete()

        response = self.client.get("/api/base-info/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["average_rating"], 0.0)
