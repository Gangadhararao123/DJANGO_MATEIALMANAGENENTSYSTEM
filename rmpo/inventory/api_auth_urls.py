# inventory/api_auth_urls.py
from django.urls import path
from .views import RegisterAPIView
urlpatterns = [
    path("", RegisterAPIView.as_view(), name="api_register"),
]
