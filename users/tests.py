from rest_framework.test import APITestCase

VALID_REGISTRATION_DATA = {
    "username": "maxmustermann",
    "email": "max.mustermann@example.com",
    "password": "SecurePass123!",
    "repeated_password": "SecurePass123!",
    "type": "customer",
}


class RegistrationTests(APITestCase):

    def test_user_can_register(self):
        url = '/api/registration/'
        data = VALID_REGISTRATION_DATA.copy()
        response = self.client.post(url, data, format='json')

        self.assertEqual(response.status_code, 201)
        self.assertIn("id", response.data)

    def test_passwords_must_match(self):
        url = '/api/registration/'
        data = VALID_REGISTRATION_DATA.copy()
        data["repeated_password"] = "DifferentPass123!"
        response = self.client.post(url, data, format='json')

        self.assertEqual(response.status_code, 400)
        self.assertIn("repeated_password", response.data)

    def test_type_must_be_valid(self):
        url = '/api/registration/'
        data = VALID_REGISTRATION_DATA.copy()
        data["type"] = "banana"
        response = self.client.post(url, data, format='json')

        self.assertEqual(response.status_code, 400)
        self.assertIn("type", response.data)