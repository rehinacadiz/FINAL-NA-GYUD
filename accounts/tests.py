from rest_framework.test import APITestCase

from .models import User


class RegistrationEndpointTests(APITestCase):
    def test_public_registration_endpoint_is_disabled(self):
        response = self.client.post(
            "/api/accounts/register/",
            {
                "username": "newuser",
                "email": "newuser@example.com",
                "password": "StrongPassword123!",
                "role": "main_admin",
            },
        )

        self.assertEqual(response.status_code, 404)


class EmailLoginTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="main_admin",
            email="admin@example.com",
            password="SecurePassword_2026!",
            role="main_admin",
        )

    def test_login_accepts_email_case_insensitively(self):
        response = self.client.post(
            "/api/accounts/login/",
            {
                "username": "ADMIN@example.com",
                "password": "SecurePassword_2026!",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["username"], self.user.username)
        self.assertEqual(response.data["role"], self.user.role)
