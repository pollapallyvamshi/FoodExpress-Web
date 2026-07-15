from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Customer,Review

class RegisterForm(UserCreationForm):

    email = forms.EmailField()

    class Meta:
        model = User
        fields = [
            'first_name',
            'last_name',
            'username',
            'email',
            'password1',
            'password2'
        ]

class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ['name', 'email', 'phone', 'address', 'profile_picture']

class ReviewForm(forms.ModelForm):

    class Meta:

        model = Review

        fields = ['rating', 'comment']

from .models import FoodItem

class FoodItemForm(forms.ModelForm):

    class Meta:
        model = FoodItem
        fields = [
        
            'category',
            'name',
            'description',
            'price',
            'available',
            'image'
        ]

        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }

class CustomerUpdateForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = [
            "name",
            "email",
            "phone",
            "address"
        ]