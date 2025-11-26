from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone

ROLE_CHOICES = (
    ("admin", "Admin"),
    ("manager", "Manager"),
    ("user", "User"),
)

class User(AbstractUser):
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="user")

    def is_admin(self):
        return self.role == "admin" or self.is_superuser

    def is_manager(self):
        return self.role == "manager"

class Category(models.Model):
    name = models.CharField(max_length=128, unique=True)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Vendor(models.Model):
    name = models.CharField(max_length=128)
    contact_email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=32, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Resource(models.Model):
    STATUS_AVAILABLE = "available"
    STATUS_LOW = "low_stock"
    STATUS_OUT = "out_of_stock"
    STATUS_CHOICES = [
        (STATUS_AVAILABLE, "Available"),
        (STATUS_LOW, "Low Stock"),
        (STATUS_OUT, "Out of Stock"),
    ]

    name = models.CharField(max_length=255)
    category = models.ForeignKey(Category, related_name="resources", on_delete=models.CASCADE)
    vendor = models.ForeignKey(Vendor, related_name="resources", on_delete=models.SET_NULL, null=True, blank=True)
    quantity = models.PositiveIntegerField(default=0)
    threshold = models.PositiveIntegerField(default=5)  # auto determine low stock
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_AVAILABLE)
    price = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-last_updated", "name"]

    def __str__(self):
        return f"{self.name} ({self.quantity})"

    def update_status(self):
        if self.quantity == 0:
            self.status = self.STATUS_OUT
        elif self.quantity <= self.threshold:
            self.status = self.STATUS_LOW
        else:
            self.status = self.STATUS_AVAILABLE
        self.save(update_fields=["status", "last_updated"])
