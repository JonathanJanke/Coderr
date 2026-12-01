from rest_framework import status
from rest_framework.test import APITestCase

from offers_app.models import Offer, OfferDetail
from users_app.models import User


class OrderAPITests(APITestCase):
    """Test order api behavior."""
    orders_url = "/api/orders/"

    def setUp(self):
        """Set up test fixtures."""
        self.business = self.create_user("business", "business")
        self.other_business = self.create_user("other-business", "business")
        self.customer = self.create_user("customer", "customer")
        self.other_customer = self.create_user("other-customer", "customer")
        self.offer = Offer.objects.create(
            user=self.business,
            title="Logo Design",
            description="Professionelles Logo.",
        )
        self.detail = OfferDetail.objects.create(
            offer=self.offer,
            title="Basic Design",
            revisions=3,
            delivery_time_in_days=5,
            price=150,
            features=["Logo", "Visitenkarten"],
            offer_type=OfferDetail.OfferType.BASIC,
        )

    def create_user(self, username, user_type):
        """Create and return a user."""
        return User.objects.create_user(
            username=username,
            email=f"{username}@example.com",
            password="SecurePass123!",
            type=user_type,
        )

    def create_order(self, customer=None):
        """Create and return an order for the authenticated user."""
        self.client.force_authenticate(user=customer or self.customer)
        return self.client.post(
            self.orders_url,
            {"offer_detail_id": self.detail.id},
            format="json",
        )

    def test_customer_can_create_order_from_offer_detail(self):
        """Verify that customer can create order from offer detail."""
        response = self.create_order()

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["customer_user"], self.customer.id)
        self.assertEqual(response.data["business_user"], self.business.id)
        self.assertEqual(response.data["title"], self.detail.title)
        self.assertEqual(response.data["revisions"], self.detail.revisions)
        self.assertEqual(
            response.data["delivery_time_in_days"],
            self.detail.delivery_time_in_days,
        )
        self.assertEqual(response.data["price"], 150)
        self.assertEqual(response.data["features"], self.detail.features)
        self.assertEqual(response.data["offer_type"], self.detail.offer_type)
        self.assertEqual(response.data["status"], "in_progress")

    def test_order_creation_requires_authentication(self):
        """Verify that order creation requires authentication."""
        response = self.client.post(
            self.orders_url,
            {"offer_detail_id": self.detail.id},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_business_user_cannot_create_order(self):
        """Verify that business user cannot create order."""
        self.client.force_authenticate(user=self.business)

        response = self.client.post(
            self.orders_url,
            {"offer_detail_id": self.detail.id},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_order_creation_requires_existing_offer_detail_id(self):
        """Verify that order creation requires existing offer detail id."""
        self.client.force_authenticate(user=self.customer)

        missing_response = self.client.post(self.orders_url, {}, format="json")
        unknown_response = self.client.post(
            self.orders_url,
            {"offer_detail_id": 999999},
            format="json",
        )

        self.assertEqual(
            missing_response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.assertIn("offer_detail_id", missing_response.data)
        self.assertEqual(
            unknown_response.status_code,
            status.HTTP_404_NOT_FOUND,
        )

    def test_authenticated_user_only_sees_related_orders(self):
        """Verify that authenticated user only sees related orders."""
        own_order = self.create_order().data
        self.create_order(customer=self.other_customer)
        self.client.force_authenticate(user=self.customer)

        customer_response = self.client.get(self.orders_url)
        self.client.force_authenticate(user=self.business)
        business_response = self.client.get(self.orders_url)

        self.assertEqual(len(customer_response.data), 1)
        self.assertEqual(customer_response.data[0]["id"], own_order["id"])
        self.assertEqual(len(business_response.data), 2)

    def test_unrelated_business_user_sees_no_orders(self):
        """Verify that unrelated business user sees no orders."""
        self.create_order()
        self.client.force_authenticate(user=self.other_business)

        response = self.client.get(self.orders_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, [])

    def test_order_list_requires_authentication(self):
        """Verify that order list requires authentication."""
        response = self.client.get(self.orders_url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_related_business_user_can_update_only_status(self):
        """Verify that related business user can update only status."""
        order = self.create_order().data
        self.client.force_authenticate(user=self.business)

        response = self.client.patch(
            f"{self.orders_url}{order['id']}/",
            {"status": "completed"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["status"], "completed")

        invalid_field_response = self.client.patch(
            f"{self.orders_url}{order['id']}/",
            {"status": "cancelled", "price": 1},
            format="json",
        )
        invalid_status_response = self.client.patch(
            f"{self.orders_url}{order['id']}/",
            {"status": "unknown"},
            format="json",
        )

        self.assertEqual(
            invalid_field_response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.assertEqual(
            invalid_status_response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        empty_response = self.client.patch(
            f"{self.orders_url}{order['id']}/",
            {},
            format="json",
        )
        self.assertEqual(
            empty_response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_non_related_user_cannot_update_order(self):
        """Verify that non related user cannot update order."""
        order = self.create_order().data

        for user in (self.customer, self.other_business):
            with self.subTest(user=user.username):
                self.client.force_authenticate(user=user)
                response = self.client.patch(
                    f"{self.orders_url}{order['id']}/",
                    {"status": "completed"},
                    format="json",
                )
                self.assertEqual(
                    response.status_code,
                    status.HTTP_403_FORBIDDEN,
                )

    def test_order_update_requires_authentication_and_existing_order(self):
        """Verify that order update requires authentication and existing order."""
        order = self.create_order().data
        self.client.force_authenticate(user=None)

        unauthenticated_response = self.client.patch(
            f"{self.orders_url}{order['id']}/",
            {"status": "completed"},
            format="json",
        )
        self.client.force_authenticate(user=self.business)
        unknown_response = self.client.patch(
            f"{self.orders_url}999999/",
            {"status": "completed"},
            format="json",
        )

        self.assertEqual(
            unauthenticated_response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )
        self.assertEqual(
            unknown_response.status_code,
            status.HTTP_404_NOT_FOUND,
        )

    def test_business_order_counts_only_requested_status(self):
        """Verify that business order counts only requested status."""
        active_order = self.create_order().data
        self.create_order(customer=self.other_customer)
        self.client.force_authenticate(user=self.business)
        self.client.patch(
            f"{self.orders_url}{active_order['id']}/",
            {"status": "completed"},
            format="json",
        )

        active_response = self.client.get(
            f"/api/order-count/{self.business.id}/"
        )
        completed_response = self.client.get(
            f"/api/completed-order-count/{self.business.id}/"
        )

        self.assertEqual(active_response.status_code, status.HTTP_200_OK)
        self.assertEqual(active_response.data, {"order_count": 1})
        self.assertEqual(completed_response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            completed_response.data,
            {"completed_order_count": 1},
        )

    def test_order_count_requires_authentication_and_business_user(self):
        """Verify that order count requires authentication and business user."""
        unauthenticated_response = self.client.get(
            f"/api/order-count/{self.business.id}/"
        )
        self.client.force_authenticate(user=self.customer)
        wrong_type_response = self.client.get(
            f"/api/order-count/{self.customer.id}/"
        )
        unknown_response = self.client.get("/api/order-count/999999/")

        self.assertEqual(
            unauthenticated_response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )
        self.assertEqual(
            wrong_type_response.status_code,
            status.HTTP_404_NOT_FOUND,
        )
        self.assertEqual(
            unknown_response.status_code,
            status.HTTP_404_NOT_FOUND,
        )
