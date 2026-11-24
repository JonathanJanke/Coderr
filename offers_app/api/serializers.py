from django.db import transaction
from rest_framework import serializers

from offers_app.models import Offer, OfferDetail


class OfferDetailSerializer(serializers.ModelSerializer):
    class Meta:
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


class OfferSerializer(serializers.ModelSerializer):
    details = OfferDetailSerializer(many=True)

    class Meta:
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
        ]
        read_only_fields = ["id", "user", "created_at", "updated_at"]

    def validate_details(self, details):
        expected_types = {choice for choice, _ in OfferDetail.OfferType.choices}
        supplied_types = [detail["offer_type"] for detail in details]

        if len(details) != 3 or set(supplied_types) != expected_types:
            raise serializers.ValidationError(
                "An offer must contain one basic, standard and premium detail."
            )

        return details

    @transaction.atomic
    def create(self, validated_data):
        details = validated_data.pop("details")
        offer = Offer.objects.create(**validated_data)
        OfferDetail.objects.bulk_create(
            [OfferDetail(offer=offer, **detail) for detail in details]
        )
        return offer
