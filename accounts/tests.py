from django.test import TestCase


class RegistrationEndpointTests(TestCase):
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
