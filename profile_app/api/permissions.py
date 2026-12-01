from rest_framework.permissions import BasePermission


class IsProfileOwner(BasePermission):
    """Allow profile modifications only for their owner."""

    message = "Only the profile owner can edit this profile."

    def has_object_permission(self, request, view, obj):
        """Return whether the authenticated user owns the profile."""
        return request.user.is_authenticated and obj.user_id == request.user.id
