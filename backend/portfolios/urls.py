from django.urls import path
from .views import PortfolioListCreateView, PortfolioDetailView

urlpatterns = [
    path("", PortfolioListCreateView.as_view(), name="portfolio-list-create"),
    path("<str:pk>/", PortfolioDetailView.as_view(), name="portfolio-detail"),
]
