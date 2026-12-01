from django.db import transaction
from rest_framework import serializers

from offers_app.models import Offer, OfferDetail


class OfferDetailSerializer(serializers.ModelSerializer):
    """Serialize and validate offer detail data."""
    price = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        coerce_to_string=False,
    )

    class Meta:
        """Configure class metadata."""
        model = OfferDetail
        fields = [
            "id",
            "title",
            "revisions",
            "delivery_time_in_days",
            "price",
            "features",
            "offer_type",
        ]
        read_only_fields = ["id"]


class OfferDetailSummarySerializer(serializers.ModelSerializer):
    """Serialize and validate offer detail summary data."""
    url = serializers.SerializerMethodField()

    class Meta:
        """Configure class metadata."""
        model = OfferDetail
        fields = ["id", "url"]

    def get_url(self, detail):
        """Return a pagination URL."""
        request = self.context.get("request")
        path = f"/api/offerdetails/{detail.id}/"
        return request.build_absolute_uri(path) if request else path


class OfferSerializer(serializers.ModelSerializer):
    """Serialize and validate offer data."""
    details = OfferDetailSerializer(many=True)
    min_price = serializers.SerializerMethodField()
    min_delivery_time = serializers.SerializerMethodField()

    class Meta:
        """Configure class metadata."""
        model = Offer
        fields = [
            "id",
            "user",
            "title",
            "image",
            "description",
            "created_at",
            "updated_at",
            "details",
            "min_price",
            "min_delivery_time",
        ]
        read_only_fields = [
            "id",
            "user",
            "created_at",
            "updated_at",
            "min_price",
            "min_delivery_time",
        ]

    def get_min_price(self, offer):
        """Return the minimum price for the offer."""
        return min(
            (detail.price for detail in offer.details.all()),
            default=None,
        )

    def get_min_delivery_time(self, offer):
        """Return the minimum delivery time for the offer."""
        return min(
            (detail.delivery_time_in_days for detail in offer.details.all()),
            default=None,
        )

    def validate_details(self, details):
        """Validate the supplied offer details."""
        expected_types = {choice for choice, _ in OfferDetail.OfferType.choices}
        supplied_types = [detail["offer_type"] for detail in details]
        supplied_type_set = set(supplied_types)

        if len(supplied_types) != len(supplied_type_set):
            raise serializers.ValidationError(
                "Each offer type may occur only once."
            )

        if self.instance is not None:
            if supplied_type_set - expected_types:
                raise serializers.ValidationError("Invalid offer type.")
            return details

        if len(details) != 3 or supplied_type_set != expected_types:
            raise serializers.ValidationError(
                "An offer must contain one basic, standard and premium detail."
            )

        return details

    @transaction.atomic
    def create(self, validated_data):
        """Create and return a new resource."""
        details = validated_data.pop("details")
        offer = Offer.objects.create(**validated_data)
        OfferDetail.objects.bulk_create(
            [OfferDetail(offer=offer, **detail) for detail in details]
        )
        return offer

    @transaction.atomic
    def update(self, instance, validated_data):
        """Update and return the resource."""
        details = validated_data.pop("details", None)

        for field, value in validated_data.items():
            setattr(instance, field, value)
        instance.save()

        if details is not None:
            existing_details = {
                detail.offer_type: detail
                for detail in instance.details.all()
            }
            for detail_data in details:
                offer_type = detail_data.pop("offer_type")
                detail = existing_details[offer_type]
                for field, value in detail_data.items():
                    setattr(detail, field, value)
                detail.save()

        return instance


class OfferListSerializer(serializers.ModelSerializer):
    """Serialize and validate offer list data."""
    details = OfferDetailSummarySerializer(many=True, read_only=True)
    min_price = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        coerce_to_string=False,
    )
    min_delivery_time = serializers.IntegerField()
    user_details = serializers.SerializerMethodField()

    class Meta:
        """Configure class metadata."""
        model = Offer
        fields = [
            "id",
            "user",
            "title",
            "image",
            "description",
            "created_at",
            "updated_at",
            "details",
            "min_price",
            "min_delivery_time",
            "user_details",
        ]

    def get_user_details(self, offer):
        """Return details for the user in the request."""
        return {
            "first_name": offer.user.first_name,
            "last_name": offer.user.last_name,
            "username": offer.user.username,
        }
