from django.shortcuts import get_object_or_404
from rest_framework.authentication import TokenAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from profile_app.models import Profile

from .permissions import IsProfileOwner
from .serializers import (
    BusinessProfileSerializer,
    CustomerProfileSerializer,
    ProfileSerializer,
)


class ProfileDetailView(APIView):
    """Retrieve and update a user's profile."""

    authentication_classes = [TokenAuthentication]

    def get_permissions(self):
        """Require ownership only for profile updates."""
        permissions = [IsAuthenticated()]
        if self.request.method == "PATCH":
            permissions.append(IsProfileOwner())
        return permissions

    def get_object(self, pk):
        """Return the profile identified by its user ID."""
        return get_object_or_404(
            Profile.objects.select_related("user"),
            user_id=pk,
        )

    def get(self, request, pk):
        """Return a complete profile representation."""
        profile = self.get_object(pk)
        return Response(
            ProfileSerializer(profile, context={"request": request}).data
        )

    def patch(self, request, pk):
        """Partially update the requesting user's profile."""
        profile = self.get_object(pk)
        self.check_object_permissions(request, profile)
        serializer = ProfileSerializer(
            profile,
            data=request.data,
            partial=True,
            context={"request": request},
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class ProfileListView(APIView):
    """List profiles for one configured user type."""

    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]
    user_type = None
    serializer_class = None

    def get(self, request):
        """Return profiles matching the configured user type."""
        profiles = Profile.objects.select_related("user").filter(
            user__type=self.user_type
        )
        serializer = self.serializer_class(
            profiles,
            many=True,
            context={"request": request},
        )
        return Response(serializer.data)


class BusinessProfileListView(ProfileListView):
    """List business profiles."""

    user_type = "business"
    serializer_class = BusinessProfileSerializer


class CustomerProfileListView(ProfileListView):
    """List customer profiles."""

    user_type = "customer"
    serializer_class = CustomerProfileSerializer
