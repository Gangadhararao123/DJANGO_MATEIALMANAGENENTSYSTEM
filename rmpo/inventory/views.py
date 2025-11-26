from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.core.cache import cache
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden

from rest_framework import viewsets, permissions, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny

from .models import Category, Vendor, Resource, User
from .serializers import (
    CategorySerializer,
    VendorSerializer,
    ResourceSerializer,
    UserSerializer
)
from .permissions import IsAdmin, IsManagerOrAdmin
from .forms import ResourceForm, CategoryForm, VendorForm, UserRegistrationForm


# ============================================================
# 🔹 ADMIN-ONLY DECORATOR
# ============================================================
def admin_only(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or request.user.role != "Admin":
            return HttpResponseForbidden("⛔ Only admin can perform this action.")
        return view_func(request, *args, **kwargs)
    return wrapper


# ============================================================
# 🔹 API VIEWS (DRF ViewSets)
# ============================================================

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ["name"]


class VendorViewSet(viewsets.ModelViewSet):
    queryset = Vendor.objects.all()
    serializer_class = VendorSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ["name"]


class ResourceViewSet(viewsets.ModelViewSet):
    serializer_class = ResourceSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ["name", "category__name", "vendor__name"]

    def get_queryset(self):
        return Resource.objects.select_related("category", "vendor").all()

    def get_permissions(self):
        if self.action in ("create", "destroy", "update", "partial_update"):
            return [IsAdmin()]
        elif self.action == "manager_update":
            return [IsManagerOrAdmin()]
        return [permissions.IsAuthenticated()]

    @action(detail=True, methods=["post"])
    def manager_update(self, request, pk=None):
        resource = get_object_or_404(Resource, pk=pk)

        if not (request.user.role in ("Manager", "Admin")):
            return Response({"detail": "Not allowed"}, status=403)

        qty = request.data.get("quantity")
        if qty is None:
            return Response({"detail": "quantity is required"}, status=400)

        resource.quantity = int(qty)
        resource.update_status()
        resource.save()

        return Response(self.get_serializer(resource).data)


# ============================================================
# 🔹 USER REGISTRATION API (JWT)
# ============================================================

class RegisterAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = UserSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response(UserSerializer(user).data, status=201)
        return Response(serializer.errors, status=400)


# ============================================================
# 🔹 TEMPLATE VIEWS (HTML PAGES)
# ============================================================

@login_required
def dashboard(request):
    summary = cache.get("dashboard_summary")

    if not summary:
        total = Resource.objects.count()
        low = Resource.objects.filter(status=Resource.STATUS_LOW).count()
        out = Resource.objects.filter(status=Resource.STATUS_OUT).count()
        recent = Resource.objects.select_related("category", "vendor").order_by("-last_updated")[:10]

        summary = {"total": total, "low": low, "out": out, "recent": recent}
        cache.set("dashboard_summary", summary, 60)

    return render(request, "inventory/dashboard.html", summary)


@login_required
def resource_list(request):
    resources = Resource.objects.select_related("category", "vendor").all()
    return render(request, "inventory/resource_list.html", {"resources": resources})


@login_required
def resource_detail(request, pk):
    resource = get_object_or_404(Resource.objects.select_related("category", "vendor"), pk=pk)
    return render(request, "inventory/resource_detail.html", {"resource": resource})


# ============================================================
# 🔹 RESOURCE CREATE (ADMIN ONLY)
# ============================================================
@login_required
@admin_only
def resource_create(request):
    if request.method == "POST":
        form = ResourceForm(request.POST)
        if form.is_valid():
            resource = form.save()
            resource.update_status()
            resource.save()
            return redirect("inventory:resource_list")
    else:
        form = ResourceForm()

    return render(request, "inventory/resource_form.html", {"form": form})


# ============================================================
# 🔹 RESOURCE EDIT (ADMIN ONLY)
# ============================================================
@login_required
@admin_only
def resource_edit(request, pk):
    resource = get_object_or_404(Resource, pk=pk)

    if request.method == "POST":
        form = ResourceForm(request.POST, instance=resource)
        if form.is_valid():
            resource = form.save()
            resource.update_status()
            resource.save()
            return redirect("inventory:resource_detail", pk=pk)
    else:
        form = ResourceForm(instance=resource)

    return render(request, "inventory/resource_form.html", {"form": form})


# ============================================================
# 🔹 RESOURCE DELETE (ADMIN ONLY)
# ============================================================
@login_required
@admin_only
def resource_delete(request, pk):
    resource = get_object_or_404(Resource, pk=pk)
    resource.delete()
    return redirect("inventory:resource_list")


# ============================================================
# 🔹 AUTH (LOGIN / REGISTER / LOGOUT)
# ============================================================

def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect("inventory:dashboard")
    else:
        form = AuthenticationForm()

    return render(request, "inventory/login.html", {"form": form})


def register_view(request):
    if request.method == "POST":
        form = UserRegistrationForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect("inventory:login")
    else:
        form = UserRegistrationForm()

    return render(request, "inventory/register.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect("inventory:login")
