import os
from io import StringIO
from unittest.mock import patch

from django.core.management import call_command
from django.core.management.base import CommandError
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


class BootstrapAdminCommandTests(APITestCase):
    bootstrap_environment = {
        "ELIGTAS_BOOTSTRAP_ADMIN_USERNAME": "bootstrap_admin",
        "ELIGTAS_BOOTSTRAP_ADMIN_EMAIL": "bootstrap@example.com",
        "ELIGTAS_BOOTSTRAP_ADMIN_PASSWORD": "Lattice-Ocean-73-Ridge",
    }

    def run_bootstrap(self):
        with patch.dict(os.environ, self.bootstrap_environment):
            call_command("bootstrap_admin", stdout=StringIO())

    def test_creates_first_main_admin(self):
        self.run_bootstrap()

        user = User.objects.get(username="bootstrap_admin")
        self.assertTrue(user.is_superuser)
        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_active)
        self.assertEqual(user.role, "main_admin")
        self.assertTrue(user.check_password("Lattice-Ocean-73-Ridge"))

    def test_resets_password_for_existing_main_admin_without_creating_another(self):
        user = User.objects.create_superuser(
            username="bootstrap_admin",
            email="bootstrap@example.com",
            password="Previous-Password-83!",
            role="main_admin",
        )

        self.run_bootstrap()

        user.refresh_from_db()
        self.assertTrue(user.check_password("Lattice-Ocean-73-Ridge"))
        self.assertEqual(User.objects.filter(is_superuser=True).count(), 1)

    def test_does_not_promote_an_existing_regular_account(self):
        User.objects.create_user(
            username="bootstrap_admin",
            email="bootstrap@example.com",
            password="Previous-Password-83!",
            role="main_admin",
        )

        with patch.dict(os.environ, self.bootstrap_environment):
            with self.assertRaises(CommandError):
                call_command("bootstrap_admin", stdout=StringIO())

        self.assertFalse(User.objects.filter(is_superuser=True).exists())
