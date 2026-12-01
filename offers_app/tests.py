import json
from copy import deepcopy

from rest_framework import status
from rest_framework.test import APITestCase

from users_app.models import User


OFFER_DATA = {
    "title": "Grafikdesign-Paket",
    "image": None,
    "description": "Ein umfassendes Grafikdesign-Paket für Unternehmen.",
    "details": [
        {
            "title": "Basic Design",
            "revisions": 2,
            "delivery_time_in_days": 5,
            "price": 100,
            "features": ["Logo Design", "Visitenkarte"],
            "offer_type": "basic",
        },
        {
            "title": "Standard Design",
            "revisions": 5,
            "delivery_time_in_days": 7,
            "price": 200,
            "features": ["Logo Design", "Visitenkarte", "Briefpapier"],
            "offer_type": "standard",
        },
        {
            "title": "Premium Design",
            "revisions": 10,
            "delivery_time_in_days": 10,
            "price": 500,
            "features": ["Logo Design", "Visitenkarte", "Briefpapier", "Flyer"],
            "offer_type": "premium",
        },
    ],
}


class OfferTestBase(APITestCase):
    """Provide shared fixtures for offer tests."""
    offers_url = "/api/offers/"

    def setUp(self):
        """Set up test fixtures."""
        self.business_user = self.create_user("designer", "business")
        self.customer_user = self.create_user("customer", "customer")
        self.other_business_user = self.create_user("other-designer", "business")

    def create_user(self, username, user_type):
        """Create and return a user."""
        return User.objects.create_user(
            username=username,
            email=f"{username}@example.com",
            password="SecurePass123!",
            type=user_type,
        )

    def authenticate(self, user):
        """Authenticate the supplied login credentials."""
        self.client.force_authenticate(user=user)

    def create_offer(self, user=None, data=None):
        """Create and return an offer for the authenticated user."""
        self.authenticate(user or self.business_user)
        response = self.client.post(
            self.offers_url,
            data or deepcopy(OFFER_DATA),
            format="json",
        )
        return response


class OfferAPITests(OfferTestBase):

    """Test offer api behavior."""
    def test_offer_list_is_public_and_paginated(self):
        """Verify that offer list is public and paginated."""
        self.create_offer()
        self.client.force_authenticate(user=None)

        response = self.client.get(self.offers_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertIn("next", response.data)
        self.assertIn("previous", response.data)
        self.assertEqual(len(response.data["results"]), 1)

    def test_business_user_can_create_offer_with_three_details(self):
        """Verify that business user can create offer with three details."""
        response = self.create_offer()

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn("id", response.data)
        self.assertEqual(response.data["title"], OFFER_DATA["title"])
        self.assertEqual(response.data["description"], OFFER_DATA["description"])
        self.assertEqual(len(response.data["details"]), 3)
        self.assertTrue(all("id" in detail for detail in response.data["details"]))

    def test_offer_creation_requires_authentication(self):
        """Verify that offer creation requires authentication."""
        response = self.client.post(
            self.offers_url,
            deepcopy(OFFER_DATA),
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_customer_cannot_create_offer(self):
        """Verify that customer cannot create offer."""
        response = self.create_offer(user=self.customer_user)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_offer_requires_exactly_three_details(self):
        """Verify that offer requires exactly three details."""
        data = deepcopy(OFFER_DATA)
        data["details"].pop()

        response = self.create_offer(data=data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("details", response.data)

    def test_offer_detail_types_must_be_unique_and_valid(self):
        """Verify that offer detail types must be unique and valid."""
        data = deepcopy(OFFER_DATA)
        data["details"][2]["offer_type"] = "basic"

        duplicate_response = self.create_offer(data=data)

        self.assertEqual(
            duplicate_response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        data = deepcopy(OFFER_DATA)
        data["details"][2]["offer_type"] = "enterprise"

        invalid_response = self.create_offer(data=data)

        self.assertEqual(
            invalid_response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_authenticated_user_can_retrieve_offer(self):
        """Verify that authenticated user can retrieve offer."""
        offer = self.create_offer().data
        self.authenticate(self.customer_user)

        response = self.client.get(f"{self.offers_url}{offer['id']}/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["id"], offer["id"])
        self.assertEqual(response.data["user"], self.business_user.id)
        self.assertEqual(len(response.data["details"]), 3)
        self.assertEqual(response.data["min_price"], 100)
        self.assertEqual(response.data["min_delivery_time"], 5)

    def test_offer_retrieval_requires_authentication(self):
        """Verify that offer retrieval requires authentication."""
        offer = self.create_offer().data
        self.client.force_authenticate(user=None)

        response = self.client.get(f"{self.offers_url}{offer['id']}/")

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_owner_can_partially_update_offer_and_detail(self):
        """Verify that owner can partially update offer and detail."""
        offer = self.create_offer().data
        basic_detail = offer["details"][0]
        patch_data = {
            "title": "Aktualisiertes Grafikdesign-Paket",
            "details": [
                {
                    "title": "Basic Design Updated",
                    "price": 120,
                    "offer_type": "basic",
                }
            ],
        }

        response = self.client.patch(
            f"{self.offers_url}{offer['id']}/",
            patch_data,
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], patch_data["title"])
        self.assertEqual(response.data["description"], OFFER_DATA["description"])
        self.assertEqual(len(response.data["details"]), 3)
        updated_basic = next(
            detail
            for detail in response.data["details"]
            if detail["offer_type"] == "basic"
        )
        self.assertEqual(updated_basic["id"], basic_detail["id"])
        self.assertEqual(updated_basic["title"], "Basic Design Updated")
        self.assertEqual(updated_basic["price"], 120)

    def test_non_owner_cannot_update_offer(self):
        """Verify that non owner cannot update offer."""
        offer = self.create_offer().data
        self.authenticate(self.other_business_user)

        response = self.client.patch(
            f"{self.offers_url}{offer['id']}/",
            {"title": "Not allowed"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_offer_update_requires_authentication(self):
        """Verify that offer update requires authentication."""
        offer = self.create_offer().data
        self.client.force_authenticate(user=None)

        response = self.client.patch(
            f"{self.offers_url}{offer['id']}/",
            {"title": "Not allowed"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_owner_can_delete_offer(self):
        """Verify that owner can delete offer."""
        offer = self.create_offer().data

        response = self.client.delete(f"{self.offers_url}{offer['id']}/")

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.authenticate(self.customer_user)
        get_response = self.client.get(f"{self.offers_url}{offer['id']}/")
        self.assertEqual(get_response.status_code, status.HTTP_404_NOT_FOUND)

    def test_non_owner_cannot_delete_offer(self):
        """Verify that non owner cannot delete offer."""
        offer = self.create_offer().data
        self.authenticate(self.other_business_user)

        response = self.client.delete(f"{self.offers_url}{offer['id']}/")

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_offer_and_detail_endpoints_return_404_for_unknown_ids(self):
        """Verify that offer and detail endpoints return 404 for unknown ids."""
        self.authenticate(self.customer_user)

        offer_response = self.client.get(f"{self.offers_url}999999/")
        detail_response = self.client.get("/api/offerdetails/999999/")

        self.assertEqual(offer_response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(detail_response.status_code, status.HTTP_404_NOT_FOUND)

    def test_authenticated_user_can_retrieve_offer_detail(self):
        """Verify that authenticated user can retrieve offer detail."""
        offer = self.create_offer().data
        detail = offer["details"][0]
        self.authenticate(self.customer_user)

        response = self.client.get(f"/api/offerdetails/{detail['id']}/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["id"], detail["id"])
        self.assertEqual(response.data["offer_type"], "basic")
        self.assertEqual(response.data["price"], 100)

    def test_offer_detail_retrieval_requires_authentication(self):
        """Verify that offer detail retrieval requires authentication."""
        offer = self.create_offer().data
        detail = offer["details"][0]
        self.client.force_authenticate(user=None)

        response = self.client.get(f"/api/offerdetails/{detail['id']}/")

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class OfferListQueryTests(OfferTestBase):
    """Test offer list query behavior."""
    def setUp(self):
        """Set up test fixtures."""
        super().setUp()
        self.first_offer = self.create_offer().data

        second_offer_data = deepcopy(OFFER_DATA)
        second_offer_data["title"] = "Webentwicklung"
        second_offer_data["description"] = "Moderne Website mit Django und React."
        for detail, price, delivery_time in zip(
            second_offer_data["details"],
            (300, 600, 900),
            (14, 21, 30),
        ):
            detail["price"] = price
            detail["delivery_time_in_days"] = delivery_time
        self.second_offer = self.create_offer(
            user=self.other_business_user,
            data=second_offer_data,
        ).data
        self.client.force_authenticate(user=None)

    def test_offer_list_can_filter_by_creator(self):
        """Verify that offer list can filter by creator."""
        response = self.client.get(
            self.offers_url,
            {"creator_id": self.business_user.id},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["id"], self.first_offer["id"])

    def test_offer_list_can_filter_by_min_price(self):
        """Verify that offer list can filter by min price."""
        response = self.client.get(self.offers_url, {"min_price": 200})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["id"], self.second_offer["id"])

    def test_offer_list_can_filter_by_max_delivery_time(self):
        """Verify that offer list can filter by max delivery time."""
        response = self.client.get(
            self.offers_url,
            {"max_delivery_time": 10},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["id"], self.first_offer["id"])

    def test_offer_list_can_search_title_and_description(self):
        """Verify that offer list can search title and description."""
        title_response = self.client.get(self.offers_url, {"search": "Grafik"})
        description_response = self.client.get(
            self.offers_url,
            {"search": "Django"},
        )

        self.assertEqual(title_response.data["count"], 1)
        self.assertEqual(
            title_response.data["results"][0]["id"],
            self.first_offer["id"],
        )
        self.assertEqual(description_response.data["count"], 1)
        self.assertEqual(
            description_response.data["results"][0]["id"],
            self.second_offer["id"],
        )

    def test_offer_list_can_order_by_min_price(self):
        """Verify that offer list can order by min price."""
        response = self.client.get(self.offers_url, {"ordering": "-min_price"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["results"][0]["id"], self.second_offer["id"])

    def test_offer_list_honors_page_size(self):
        """Verify that offer list honors page size."""
        response = self.client.get(self.offers_url, {"page_size": 1})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 2)
        self.assertEqual(len(response.data["results"]), 1)
        self.assertIsNotNone(response.data["next"])

    def test_offer_list_returns_min_price_as_number(self):
        """Return the calculated minimum price as a JSON number."""
        response = self.client.get(self.offers_url)

        rendered = json.loads(response.rendered_content)
        self.assertIsInstance(rendered["results"][0]["min_price"], float)
