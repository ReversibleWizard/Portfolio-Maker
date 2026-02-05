from django.urls import path
from . import views

urlpatterns = [
    path("", views.UserListCreateView.as_view(), name="user-list-create"),
    path("<int:pk>/", views.UserDetailView.as_view(), name="user-detail"),
    path("refresh-social/", views.SocialRefreshView.as_view(), name="social-refresh"),
    path("social-data/", views.SocialDataView.as_view(), name="social-data"),
]
