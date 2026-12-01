from django.contrib import admin

from .models import Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    """Expose profiles in Django admin."""

    list_display = ["user", "location", "uploaded_at"]
