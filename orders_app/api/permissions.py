from rest_framework.permissions import BasePermission


class IsCustomerUser(BasePermission):
    """Check the customer user permission."""
    message = "Only customer users can create orders."

    def has_permission(self, request, view):
        """Return whether the request has permission for this view."""
        return (
            request.user.is_authenticated
            and request.user.type == "customer"
        )


class IsOrderBusinessUser(BasePermission):
    """Check the order business user permission."""
    message = "Only the related business user can update this order."

    def has_object_permission(self, request, view, obj):
        """Return whether the request has permission for the object."""
        return (
            request.user.is_authenticated
            and request.user.type == "business"
            and obj.business_user_id == request.user.id
        )