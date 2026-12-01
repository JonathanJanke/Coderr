from rest_framework import serializers

from orders_app.models import Order


class OrderSerializer(serializers.ModelSerializer):
    """Serialize and validate order data."""
    price = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        coerce_to_string=False,
    )

    class Meta:
        """Configure class metadata."""
        model = Order
        fields = [
            "id",
            "customer_user",
            "business_user",
            "title",
            "revisions",
            "delivery_time_in_days",
            "price",
            "features",
            "offer_type",
            "status",
            "created_at",
            "updated_at",
        ]


class OrderCreateSerializer(serializers.Serializer):
    """Serialize and validate order create data."""
    offer_detail_id = serializers.IntegerField()


class OrderStatusSerializer(serializers.ModelSerializer):
    """Serialize and validate order status data."""
    class Meta:
        """Configure class metadata."""
        model = Order
        fields = ["status"]

    def validate(self, attrs):
        """Validate the supplied data."""
        if "status" not in self.initial_data:
            raise serializers.ValidationError(
                {"status": "This field is required."}
            )
        unsupported_fields = set(self.initial_data) - {"status"}
        if unsupported_fields:
            raise serializers.ValidationError(
                {
                    "non_field_errors": [
                        "Only the status field may be updated."
                    ]
                }
            )
        return attrs
