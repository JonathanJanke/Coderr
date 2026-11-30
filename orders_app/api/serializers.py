from rest_framework import serializers

from orders_app.models import Order


class OrderSerializer(serializers.ModelSerializer):
    price = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        coerce_to_string=False,
    )

    class Meta:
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
    offer_detail_id = serializers.IntegerField()


class OrderStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = ["status"]

    def validate(self, attrs):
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
