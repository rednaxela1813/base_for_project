# config/users/urls.py

from django.urls import path

from .api_views import UserAdminListView, UserAdminDetailView

urlpatterns = [
    path("users/", UserAdminListView.as_view(), name="users-admin-list"),
    path("users/<uuid:public_id>/", UserAdminDetailView.as_view(), name="users-admin-detail"),
    
]
