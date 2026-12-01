import tempfile

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from rest_framework import status
from rest_framework.test import APITestCase

from users_app.models import User

from .models import Profile


class ProfileAPITests(APITestCase):
    """Verify profile retrieval, lists, and ownership rules."""

    profile_url = "/api/profile/"

    def setUp(self):
        """Create a business and customer profile."""
        self.media_directory = tempfile.TemporaryDirectory()
        self.media_override = override_settings(
            MEDIA_ROOT=self.media_directory.name
        )
        self.media_override.enable()
        self.addCleanup(self.media_override.disable)
        self.addCleanup(self.media_directory.cleanup)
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

    def test_authenticated_user_can_retrieve_complete_profile(self):
        """Return empty strings for unset profile fields."""
        self.client.force_authenticate(user=self.customer)

        response = self.client.get(f"{self.profile_url}{self.business.id}/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["user"], self.business.id)
        self.assertEqual(response.data["username"], "business")
        self.assertEqual(response.data["type"], "business")
        self.assertEqual(response.data["email"], "business@example.com")
        for field in (
            "first_name",
            "last_name",
            "location",
            "tel",
            "description",
            "working_hours",
        ):
            self.assertEqual(response.data[field], "")

    def test_profile_retrieval_requires_authentication(self):
        """Reject anonymous profile retrieval."""
        response = self.client.get(f"{self.profile_url}{self.business.id}/")

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_owner_can_update_profile_and_file(self):
        """Update user/profile fields and retain upload metadata."""
        self.client.force_authenticate(user=self.business)
        upload = SimpleUploadedFile(
            "profile.txt",
            b"profile",
            content_type="text/plain",
        )

        response = self.client.patch(
            f"{self.profile_url}{self.business.id}/",
            {
                "first_name": "Max",
                "last_name": "Mustermann",
                "location": "Berlin",
                "tel": "987654321",
                "description": "Business description",
                "working_hours": "10-18",
                "email": "new-business@example.com",
                "file": upload,
            },
            format="multipart",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["first_name"], "Max")
        self.assertEqual(response.data["email"], "new-business@example.com")
        self.assertTrue(response.data["file"])
        self.assertIsNotNone(self.business.profile.uploaded_at)

    def test_non_owner_cannot_update_profile(self):
        """Reject profile updates by other users."""
        self.client.force_authenticate(user=self.customer)

        response = self.client.patch(
            f"{self.profile_url}{self.business.id}/",
            {"location": "Hamburg"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_profile_update_rejects_read_only_and_empty_input(self):
        """Reject unsupported-only and empty profile updates."""
        self.client.force_authenticate(user=self.customer)

        read_only_response = self.client.patch(
            f"{self.profile_url}{self.customer.id}/",
            {"username": "changed", "type": "business"},
            format="json",
        )
        empty_response = self.client.patch(
            f"{self.profile_url}{self.customer.id}/",
            {},
            format="json",
        )

        self.assertEqual(
            read_only_response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.assertEqual(
            empty_response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_profile_lists_filter_by_user_type(self):
        """Return authenticated profile lists by role."""
        anonymous_response = self.client.get("/api/profiles/business/")
        self.client.force_authenticate(user=self.customer)

        business_response = self.client.get("/api/profiles/business/")
        customer_response = self.client.get("/api/profiles/customer/")

        self.assertEqual(
            anonymous_response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )
        self.assertEqual(
            [item["user"] for item in business_response.data],
            [self.business.id],
        )
        self.assertEqual(
            [item["user"] for item in customer_response.data],
            [self.customer.id],
        )
        self.assertIn("uploaded_at", customer_response.data[0])

    def test_every_new_user_has_one_profile(self):
        """Create a profile through the user lifecycle signal."""
        self.assertEqual(Profile.objects.filter(user=self.business).count(), 1)
