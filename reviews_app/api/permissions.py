from rest_framework.permissions import BasePermission


class IsCustomerUser(BasePermission):
    """Check the customer user permission."""
    message = "Only customer users can create reviews."

    def has_permission(self, request, view):
        """Return whether the request has permission for this view."""
        return (
            request.user.is_authenticated
            and request.user.type == "customer"
        )


class IsReviewOwner(BasePermission):
    """Check the review owner permission."""
    message = "Only the reviewer can modify this review."

    def has_object_permission(self, request, view, obj):
        """Return whether the request has permission for the object."""
        return obj.reviewer_id == request.user.id