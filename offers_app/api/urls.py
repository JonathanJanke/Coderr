from django.urls import path

from .views import OfferDetailItemView, OfferDetailView, OffersListView

urlpatterns = [
    path("offers/", OffersListView.as_view()),
    path("offers/<int:id>/", OfferDetailView.as_view()),
    path("offerdetails/<int:id>/", OfferDetailItemView.as_view()),
]
