from django.urls import path

from .views import ReviewDetailView, ReviewsListView

urlpatterns = [
    path("reviews/", ReviewsListView.as_view()),
    path("reviews/<int:id>/", ReviewDetailView.as_view()),
]
