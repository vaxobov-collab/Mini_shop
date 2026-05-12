from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ADMIN = 'admin'
    CLIENT = 'client'

    ROLE_CHOICES = [
        (ADMIN, 'Admin'),
        (CLIENT, 'Client'),
    ]

    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default=CLIENT)

    def is_admin(self):
        return self.role == self.ADMIN