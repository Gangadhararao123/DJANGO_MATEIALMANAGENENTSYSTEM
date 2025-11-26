from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    CategoryViewSet,
    VendorViewSet,
    ResourceViewSet,
    dashboard,
    resource_list,
    resource_detail,
    resource_create,
    resource_edit,
    resource_delete,
    login_view,
    register_view,
    logout_view,
)

router = DefaultRouter()
router.register(r"categories", CategoryViewSet, basename="category")
router.register(r"vendors", VendorViewSet, basename="vendor")
router.register(r"resources", ResourceViewSet, basename="resource")

app_name = "inventory"

urlpatterns = [
    # =======================
    # TEMPLATE WEBPAGES
    # =======================
    path("", dashboard, name="dashboard"),

    # Resources
    path("resources/", resource_list, name="resource_list"),
    path("resources/create/", resource_create, name="resource_create"),   # ✔ FIXED
    path("resource/<int:pk>/", resource_detail, name="resource_detail"),
    path("resource/<int:pk>/edit/", resource_edit, name="resource_edit"),  # ✔ Added
    path("resource/<int:pk>/delete/", resource_delete, name="resource_delete"),  # ✔ Added

    # Auth pages
    path("login/", login_view, name="login"),
    path("register/", register_view, name="register"),
    path("logout/", logout_view, name="logout"),

    # =======================
    # API ROUTES
    # =======================
    path("api/", include(router.urls)),
]
