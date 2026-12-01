from rest_framework import status
from rest_framework.test import APITestCase

from users_app.models import User


class ReviewAPITests(APITestCase):
    """Test review api behavior."""
    reviews_url = "/api/reviews/"

    def setUp(self):
        """Set up test fixtures."""
        self.business = self.create_user("business", "business")
        self.other_business = self.create_user("other-business", "business")
        self.customer = self.create_user("customer", "customer")
        self.other_customer = self.create_user("other-customer", "customer")

    def create_user(self, username, user_type):
        """Create and return a user."""
        return User.objects.create_user(
            username=username,
            email=f"{username}@example.com",
            password="SecurePass123!",
            type=user_type,
        )

    def create_review(self, reviewer=None, business=None, **overrides):
        """Create and return a review for the authenticated user."""
        self.client.force_authenticate(user=reviewer or self.customer)
        data = {
            "business_user": (business or self.business).id,
            "rating": 4,
            "description": "Sehr professioneller Service.",
        }
        data.update(overrides)
        return self.client.post(self.reviews_url, data, format="json")

    def test_customer_can_create_review(self):
        """Verify that customer can create review."""
        response = self.create_review()

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["business_user"], self.business.id)
        self.assertEqual(response.data["reviewer"], self.customer.id)
        self.assertEqual(response.data["rating"], 4)
        self.assertEqual(
            response.data["description"],
            "Sehr professioneller Service.",
        )

    def test_review_creation_requires_customer_authentication(self):
        """Verify that review creation requires customer authentication."""
        unauthenticated_response = self.client.post(
            self.reviews_url,
            {"business_user": self.business.id, "rating": 4},
            format="json",
        )
        self.client.force_authenticate(user=self.business)
        business_response = self.client.post(
            self.reviews_url,
            {"business_user": self.other_business.id, "rating": 4},
            format="json",
        )

        self.assertEqual(
            unauthenticated_response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )
        self.assertEqual(
            business_response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_review_creation_validates_target_rating_and_duplicate(self):
        """Verify that review creation validates target rating and duplicate."""
        wrong_target_response = self.create_review(business=self.customer)
        self.assertEqual(
            wrong_target_response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        invalid_rating_response = self.create_review(rating=6)
        self.assertEqual(
            invalid_rating_response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        first_response = self.create_review()
        duplicate_response = self.create_review()

        self.assertEqual(first_response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(
            duplicate_response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_review_list_requires_authentication(self):
        """Verify that review list requires authentication."""
        response = self.client.get(self.reviews_url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_authenticated_user_can_filter_and_order_reviews(self):
        """Verify that authenticated user can filter and order reviews."""
        self.create_review(
            reviewer=self.customer,
            business=self.business,
            rating=3,
        )
        self.create_review(
            reviewer=self.other_customer,
            business=self.business,
            rating=5,
        )
        self.create_review(
            reviewer=self.customer,
            business=self.other_business,
            rating=4,
        )
        self.client.force_authenticate(user=self.business)

        all_response = self.client.get(self.reviews_url)
        business_response = self.client.get(
            self.reviews_url,
            {"business_user_id": self.business.id},
        )
        reviewer_response = self.client.get(
            self.reviews_url,
            {"reviewer_id": self.customer.id},
        )
        ordered_response = self.client.get(
            self.reviews_url,
            {"ordering": "-rating"},
        )

        self.assertEqual(all_response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(all_response.data), 3)
        self.assertEqual(len(business_response.data), 2)
        self.assertEqual(len(reviewer_response.data), 2)
        self.assertEqual(ordered_response.data[0]["rating"], 5)

    def test_review_list_rejects_invalid_query_parameters(self):
        """Verify that review list rejects invalid query parameters."""
        self.client.force_authenticate(user=self.customer)

        id_response = self.client.get(
            self.reviews_url,
            {"business_user_id": "invalid"},
        )
        ordering_response = self.client.get(
            self.reviews_url,
            {"ordering": "title"},
        )

        self.assertEqual(id_response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            ordering_response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_reviewer_can_partially_update_review(self):
        """Verify that reviewer can partially update review."""
        review = self.create_review().data

        response = self.client.patch(
            f"{self.reviews_url}{review['id']}/",
            {"rating": 5, "description": "Noch besser als erwartet!"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["rating"], 5)
        self.assertEqual(
            response.data["description"],
            "Noch besser als erwartet!",
        )

        invalid_response = self.client.patch(
            f"{self.reviews_url}{review['id']}/",
            {"rating": 2, "business_user": self.other_business.id},
            format="json",
        )
        self.assertEqual(
            invalid_response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        empty_response = self.client.patch(
            f"{self.reviews_url}{review['id']}/",
            {},
            format="json",
        )
        self.assertEqual(
            empty_response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_non_reviewer_cannot_update_review(self):
        """Verify that non reviewer cannot update review."""
        review = self.create_review().data
        self.client.force_authenticate(user=self.other_customer)

        response = self.client.patch(
            f"{self.reviews_url}{review['id']}/",
            {"rating": 1},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_reviewer_can_delete_review(self):
        """Verify that reviewer can delete review."""
        review = self.create_review().data

        response = self.client.delete(
            f"{self.reviews_url}{review['id']}/"
        )

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_non_reviewer_cannot_delete_review(self):
        """Verify that non reviewer cannot delete review."""
        review = self.create_review().data
        self.client.force_authenticate(user=self.other_customer)

        response = self.client.delete(
            f"{self.reviews_url}{review['id']}/"
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_review_mutations_require_authentication(self):
        """Verify that review mutations require authentication."""
        review = self.create_review().data
        self.client.force_authenticate(user=None)

        patch_response = self.client.patch(
            f"{self.reviews_url}{review['id']}/",
            {"rating": 5},
            format="json",
        )
        delete_response = self.client.delete(
            f"{self.reviews_url}{review['id']}/"
        )

        self.assertEqual(
            patch_response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )
        self.assertEqual(
            delete_response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    def test_review_mutations_return_404_for_unknown_id(self):
        """Verify that review mutations return 404 for unknown id."""
        self.client.force_authenticate(user=self.customer)

        patch_response = self.client.patch(
            f"{self.reviews_url}999999/",
            {"rating": 5},
            format="json",
        )
        delete_response = self.client.delete(
            f"{self.reviews_url}999999/"
        )

        self.assertEqual(
            patch_response.status_code,
            status.HTTP_404_NOT_FOUND,
        )
        self.assertEqual(
            delete_response.status_code,
            status.HTTP_404_NOT_FOUND,
        )
