from rest_framework.permissions import BasePermission


class IsBusinessUser(BasePermission):
    """Check the business user permission."""
    message = "Only business users can create offers."

    def has_permission(self, request, view):
        """Return whether the request has permission for this view."""
        return (
            request.user.is_authenticated
            and request.user.type == "business"
        )


class IsOfferOwner(BasePermission):
    """Check the offer owner permission."""
    message = "Only the owner can modify this offer."

    def has_object_permission(self, request, view, obj):
        """Return whether the request has permission for the object."""
        return obj.user_id == request.user.id
