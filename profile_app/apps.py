from django.apps import AppConfig


class ProfileConfig(AppConfig):
    """Configure profile models and signal registration."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "profile_app"

    def ready(self):
        """Register profile lifecycle signals."""
        from . import signals

        return signals
