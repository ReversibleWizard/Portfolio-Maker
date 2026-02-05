from django.urls import path
from .views import (
    ResumeParserView,
    ResumeRetrieveView,
    GeneratePortfolioDataView,
    GetPortfolioDataView,
)

urlpatterns = [
    # Upload & parse resume
    path("upload/", ResumeParserView.as_view(), name="resume-upload"),

    # Fetch parsed resume
    path("get/<str:resume_id>/", ResumeRetrieveView.as_view(), name="resume-get"),

    # Generate structured portfolio data
    path("generate-portfolio/<str:resume_id>/", GeneratePortfolioDataView.as_view(), name="generate-portfolio"),

    # Fetch structured portfolio data
    path("portfolio/<str:resume_id>/", GetPortfolioDataView.as_view(), name="get-portfolio"),
]
