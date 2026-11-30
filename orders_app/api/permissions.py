from rest_framework.permissions import BasePermission


class IsCustomerUser(BasePermission):
    message = "Only customer users can create orders."

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.type == "customer"
        )


class IsOrderBusinessUser(BasePermission):
    message = "Only the related business user can update this order."

    def has_object_permission(self, request, view, obj):
        return (
            request.user.is_authenticated
            and request.user.type == "business"
            and obj.business_user_id == request.user.id
        )