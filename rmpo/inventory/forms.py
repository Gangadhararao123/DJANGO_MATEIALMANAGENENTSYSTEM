from django import forms
from .models import Resource, Category, Vendor, User
from django.contrib.auth.forms import UserCreationForm

class ResourceForm(forms.ModelForm):
    class Meta:
        model = Resource
        fields = ["name","category","vendor","quantity","threshold","price"]

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ["name","description"]

class VendorForm(forms.ModelForm):
    class Meta:
        model = Vendor
        fields = ["name","contact_email","phone"]

class UserRegistrationForm(UserCreationForm):
    role = forms.ChoiceField(choices=User._meta.get_field("role").choices)
    class Meta:
        model = User
        fields = ("username","email","first_name","last_name","role")
