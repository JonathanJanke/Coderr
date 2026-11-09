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

        
        with self.subTest("status code"):
            self.assertEqual(response.status_code, 201)
        with self.subTest("user id"):
            self.assertIn("user_id", response.data)

    def test_username_must_be_unique(self):
        url = '/api/registration/'
        self.client.post(url, VALID_REGISTRATION_DATA.copy(), format='json')
        data = VALID_REGISTRATION_DATA.copy()
        data["email"] = "other.email@example.com"
        response = self.client.post(url, data, format='json')

        with self.subTest("status code"):
            self.assertEqual(response.status_code, 400)
        with self.subTest("username"):
            self.assertIn("username", response.data)

    def test_email_must_be_unique(self):
        url = '/api/registration/'
        self.client.post(url, VALID_REGISTRATION_DATA.copy(), format='json')
        data = VALID_REGISTRATION_DATA.copy()
        data["username"] = "otherusername"
        response = self.client.post(url, data, format='json')

        with self.subTest("status code"):
            self.assertEqual(response.status_code, 400)
        with self.subTest("email"):
            self.assertIn("email", response.data)

    def test_passwords_must_match(self):
        url = '/api/registration/'
        data = VALID_REGISTRATION_DATA.copy()
        data["repeated_password"] = "DifferentPass123!"
        response = self.client.post(url, data, format='json')

        with self.subTest("status code"):
            self.assertEqual(response.status_code, 400)
        with self.subTest("repeated password"):
            self.assertIn("repeated_password", response.data)

    def test_type_must_be_valid(self):
        url = '/api/registration/'
        data = VALID_REGISTRATION_DATA.copy()
        data["type"] = "banana"
        response = self.client.post(url, data, format='json')

        with self.subTest("status code"):
            self.assertEqual(response.status_code, 400)


class LoginTests(APITestCase):

    def setUp(self):
        self.client.post('/api/registration/', VALID_REGISTRATION_DATA.copy(), format='json')

    def test_login_with_wrong_password_returns_401(self):
        url = '/api/login/'
        data = {
            "username": VALID_REGISTRATION_DATA["username"],
            "password": "WrongPassword123!",
        }
        response = self.client.post(url, data, format='json')

        self.assertEqual(response.status_code, 401)
    