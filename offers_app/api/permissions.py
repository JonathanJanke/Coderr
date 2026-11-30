from rest_framework.permissions import BasePermission


class IsBusinessUser(BasePermission):
    message = "Only business users can create offers."

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.type == "business"
        )


class IsOfferOwner(BasePermission):
    message = "Only the owner can modify this offer."

    def has_object_permission(self, request, view, obj):
        return obj.user_id == request.user.id
