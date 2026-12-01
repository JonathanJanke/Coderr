from rest_framework import serializers

from reviews_app.models import Review


class ReviewSerializer(serializers.ModelSerializer):
    """Serialize and validate review data."""
    class Meta:
        """Configure class metadata."""
        model = Review
        fields = [
            "id",
            "business_user",
            "reviewer",
            "rating",
            "description",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "reviewer", "created_at", "updated_at"]

    def validate_business_user(self, business_user):
        """Validate that the user is a business user."""
        if business_user.type != "business":
            raise serializers.ValidationError(
                "Reviews can only target business users."
            )
        return business_user

    def validate(self, attrs):
        """Validate the supplied data."""
        if self.instance is not None:
            supported_fields = {"rating", "description"}
            supplied_fields = set(self.initial_data)
            if not supplied_fields.intersection(supported_fields):
                raise serializers.ValidationError(
                    {
                        "non_field_errors": (
                            "At least one of rating or description is required."
                        )
                    }
                )
            unsupported_fields = supplied_fields - supported_fields
            if unsupported_fields:
                raise serializers.ValidationError(
                    {"non_field_errors": "Only rating and description can be updated."}
                )
        else:
            reviewer = self.context["request"].user
            business_user = attrs.get("business_user")
            if (
                business_user is not None
                and Review.objects.filter(
                    business_user=business_user,
                    reviewer=reviewer,
                ).exists()
            ):
                raise serializers.ValidationError(
                    {
                        "business_user": (
                            "A reviewer can only review a business user once."
                        )
                    }
                )

        return attrs
