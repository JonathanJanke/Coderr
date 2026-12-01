from rest_framework import serializers

from profile_app.models import Profile
from users_app.models import User


class ProfileSerializer(serializers.ModelSerializer):
    """Serialize and update a complete user profile."""

    user = serializers.IntegerField(source="user_id", read_only=True)
    username = serializers.CharField(source="user.username", read_only=True)
    first_name = serializers.CharField(
        source="user.first_name",
        required=False,
        allow_blank=True,
    )
    last_name = serializers.CharField(
        source="user.last_name",
        required=False,
        allow_blank=True,
    )
    type = serializers.CharField(source="user.type", read_only=True)
    email = serializers.EmailField(source="user.email", required=False)
    created_at = serializers.DateTimeField(
        source="user.date_joined",
        read_only=True,
    )

    class Meta:
        """Define complete profile output and editable profile fields."""

        model = Profile
        fields = [
            "user",
            "username",
            "first_name",
            "last_name",
            "file",
            "location",
            "tel",
            "description",
            "working_hours",
            "type",
            "email",
            "created_at",
        ]

    def validate_email(self, value):
        """Reject an email assigned to another user."""
        if (
            self.instance.user.email != value
            and User.objects.filter(email=value).exists()
        ):
            raise serializers.ValidationError("Email already exists.")
        return value

    def validate(self, attrs):
        """Require editable fields and reject unsupported PATCH input."""
        if self.instance is not None:
            supported_fields = {
                "first_name",
                "last_name",
                "file",
                "location",
                "tel",
                "description",
                "working_hours",
                "email",
            }
            supplied_fields = set(self.initial_data)
            if not supplied_fields:
                raise serializers.ValidationError(
                    {"non_field_errors": "At least one profile field is required."}
                )
            if supplied_fields - supported_fields:
                raise serializers.ValidationError(
                    {"non_field_errors": "Only profile fields can be updated."}
                )
        return attrs

    def update(self, instance, validated_data):
        """Update user and profile fields as one operation."""
        user_data = validated_data.pop("user", {})
        for field, value in user_data.items():
            setattr(instance.user, field, value)
        if user_data:
            instance.user.save(update_fields=list(user_data))

        for field, value in validated_data.items():
            setattr(instance, field, value)
        instance.save()
        return instance


class BusinessProfileSerializer(ProfileSerializer):
    """Serialize profiles in the documented business list shape."""

    class Meta(ProfileSerializer.Meta):
        """Restrict business lists to business profile fields."""

        fields = [
            "user",
            "username",
            "first_name",
            "last_name",
            "file",
            "location",
            "tel",
            "description",
            "working_hours",
            "type",
        ]


class CustomerProfileSerializer(ProfileSerializer):
    """Serialize profiles in the documented customer list shape."""

    class Meta(ProfileSerializer.Meta):
        """Restrict customer lists to customer profile fields."""

        fields = [
            "user",
            "username",
            "first_name",
            "last_name",
            "file",
            "uploaded_at",
            "type",
        ]
