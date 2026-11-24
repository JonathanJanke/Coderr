from rest_framework import status
from rest_framework.authentication import TokenAuthentication
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from offers_app.models import Offer

from .permissions import IsBusinessUser
from .serializers import OfferSerializer


class OffersListView(APIView):
    authentication_classes = [TokenAuthentication]

    def get_permissions(self):
        if self.request.method == "POST":
            return [IsAuthenticated(), IsBusinessUser()]
        return [AllowAny()]

    def get_queryset(self):
        return Offer.objects.all()

    def get(self, request):
        offers = self.get_queryset()
        return Response([{
            "id": offer.id,
            "title": offer.title,
            "description": offer.description,
            "image": offer.image.url if offer.image else None,
            "created_at": offer.created_at,
            "updated_at": offer.updated_at,
        } for offer in offers])

    def post(self, request):
        serializer = OfferSerializer(
            data=request.data,
            context={"request": request},
        )
        serializer.is_valid(raise_exception=True)
        offer = serializer.save(user=request.user)
        return Response(
            OfferSerializer(offer, context={"request": request}).data,
            status=status.HTTP_201_CREATED,
        )
