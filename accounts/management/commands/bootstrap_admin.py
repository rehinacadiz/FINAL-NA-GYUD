import os

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction


ENVIRONMENT_KEYS = (
    "ELIGTAS_BOOTSTRAP_ADMIN_USERNAME",
    "ELIGTAS_BOOTSTRAP_ADMIN_EMAIL",
    "ELIGTAS_BOOTSTRAP_ADMIN_PASSWORD",
)


class Command(BaseCommand):
    help = "Create or reset the first main-admin account from temporary environment variables."

    def handle(self, *args, **options):
        config = {key: os.environ.get(key) for key in ENVIRONMENT_KEYS}
        configured = [key for key, value in config.items() if value is not None]

        if not configured:
            self.stdout.write("Admin bootstrap is not configured; skipped.")
            return

        missing = [key for key, value in config.items() if value is None]
        if missing:
            raise CommandError(
                "Set all three ELIGTAS_BOOTSTRAP_ADMIN_* variables or remove them."
            )

        username = config[ENVIRONMENT_KEYS[0]].strip()
        email = config[ENVIRONMENT_KEYS[1]].strip()
        password = config[ENVIRONMENT_KEYS[2]]

        if not username or not email or not password:
            raise CommandError("Bootstrap username, email, and password must not be empty.")

        User = get_user_model()
        try:
            username = User._meta.get_field(User.USERNAME_FIELD).clean(username, None)
            email = User._meta.get_field("email").clean(email, None)
        except ValidationError as error:
            raise CommandError("; ".join(error.messages)) from error

        with transaction.atomic():
            existing = User.objects.filter(
                **{User.USERNAME_FIELD: username}
            ).first()
            email_matches = User.objects.filter(email__iexact=email)
            if existing:
                email_matches = email_matches.exclude(pk=existing.pk)
            if email_matches.exists():
                raise CommandError(
                    "That email already belongs to another account; use a unique email."
                )

            if existing:
                if not existing.is_superuser or existing.role != "main_admin":
                    raise CommandError(
                        "That username already belongs to a non-main-admin account; "
                        "it was not changed."
                    )
                if existing.email.casefold() != email.casefold():
                    raise CommandError(
                        "The existing main-admin account has a different email; "
                        "it was not changed."
                    )
                self._validate_password(password, existing)
                if not existing.check_password(password):
                    existing.set_password(password)
                    existing.save(update_fields=["password"])
                    self.stdout.write(
                        self.style.SUCCESS("Main-admin password updated.")
                    )
                else:
                    self.stdout.write("Main-admin account already exists; skipped.")
                return

            if User.objects.filter(is_superuser=True).exists():
                self.stdout.write(
                    "Another superuser already exists; no account was created."
                )
                return

            candidate = User(
                **{
                    User.USERNAME_FIELD: username,
                    "email": email,
                    "role": "main_admin",
                }
            )
            self._validate_password(password, candidate)
            User.objects.create_superuser(
                username=username,
                email=email,
                password=password,
                role="main_admin",
            )
            self.stdout.write(
                self.style.SUCCESS("Initial main-admin account created.")
            )

    @staticmethod
    def _validate_password(password, user):
        try:
            validate_password(password, user=user)
        except ValidationError as error:
            raise CommandError("; ".join(error.messages)) from error
