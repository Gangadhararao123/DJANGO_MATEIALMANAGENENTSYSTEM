from rest_framework import serializers
from .models import Category, Vendor, Resource, User
from django.utils import timezone

class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True)
    class Meta:
        model = User
        fields = ("id","username","email","password","first_name","last_name","role")

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = "__all__"

class VendorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vendor
        fields = "__all__"

class ResourceSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(queryset=Category.objects.all(), source="category", write_only=True)
    vendor = VendorSerializer(read_only=True)
    vendor_id = serializers.PrimaryKeyRelatedField(queryset=Vendor.objects.all(), source="vendor", write_only=True, allow_null=True, required=False)

    class Meta:
        model = Resource
        fields = ("id","name","category","category_id","vendor","vendor_id","quantity","threshold","status","price","last_updated")

    def create(self, validated_data):
        res = super().create(validated_data)
        res.update_status()
        return res

    def update(self, instance, validated_data):
        instance = super().update(instance, validated_data)
        instance.update_status()
        return instance
