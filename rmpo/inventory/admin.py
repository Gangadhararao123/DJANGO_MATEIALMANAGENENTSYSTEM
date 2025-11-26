from django.contrib import admin
from .models import User, Category, Vendor, Resource
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    fieldsets = DjangoUserAdmin.fieldsets + (
        ("Role", {"fields": ("role",)}),
    )
admin.site.register(Category)
admin.site.register(Vendor)
admin.site.register(Resource)
