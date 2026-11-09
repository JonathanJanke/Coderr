from django.contrib.auth.models import AbstractUser
from django.db import models

from .manager import UserManager


class User(AbstractUser):
    """Represent an account identified by a unique email address."""

    username = models.CharField(max_length=150, unique=True)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=128)
    type = models.CharField(max_length=50)

    objects = UserManager()

    USERNAME_FIELD = "username"

    def __str__(self):
        """Return the user's full name for readable representations."""
        return self.username