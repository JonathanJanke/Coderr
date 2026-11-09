from django.contrib.auth.base_user import BaseUserManager

class UserManager(BaseUserManager):
    """Create users with email addresses as their login identifiers."""

    use_in_migrations = True

    def create_user(self, email, password=None, **extra_fields):
        """Create a user with a normalized email address and a hashed password."""
        if not email:
            raise ValueError("Invalid request data.")

        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        """Create a superuser and require staff and administrator privileges."""
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Invalid request data.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Invalid request data.")

        return self.create_user(email, password, **extra_fields)
