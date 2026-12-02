from django.contrib.auth.models import AbstractUser
from django.db import models


ROLE_CHOICES = (
    ('main_admin', 'Main Admin'),
    ('safety_admin', 'Safety Office Admin'),
    ('university_admin', 'University Admin'),
    ('drrm_admin', 'DRRM Team Admin'),
)

STATUS_CHOICES = (
    ('active', 'Active'),
    ('inactive', 'Inactive'),
)


class User(AbstractUser):
    REQUIRED_FIELDS = ['email', 'role']

    role = models.CharField(
        max_length=30,
        choices=ROLE_CHOICES
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='active'
    )

    phone = models.CharField(
        max_length=15,
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"
