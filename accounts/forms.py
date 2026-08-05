from django import forms
from django.contrib.auth.models import User
from .models import Profile

class UserRegisterForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Enter Password'}))
    confirm_password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Confirm Password'}))
    phone = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Phone Number'}))
    address = forms.CharField(required=False, widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Delivery Address'}))

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email Address'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First Name'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last Name'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")
        if password != confirm_password:
            raise forms.ValidationError("Passwords do not match!")
        return cleaned_data


class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['phone', 'address', 'favorite_pizza_category', 'preferred_crust']
        widgets = {
            'phone': forms.TextInput(attrs={'class': 'form-control', 'style': 'background: rgba(0,0,0,0.4); border: 1px solid var(--border-color); color: #fff; padding: 0.7rem; border-radius: 8px; width: 100%;'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'style': 'background: rgba(0,0,0,0.4); border: 1px solid var(--border-color); color: #fff; padding: 0.7rem; border-radius: 8px; width: 100%;'}),
            'favorite_pizza_category': forms.TextInput(attrs={'class': 'form-control', 'style': 'background: rgba(0,0,0,0.4); border: 1px solid var(--border-color); color: #fff; padding: 0.7rem; border-radius: 8px; width: 100%;'}),
            'preferred_crust': forms.Select(attrs={'class': 'form-control', 'style': 'background: rgba(0,0,0,0.4); border: 1px solid var(--border-color); color: #fff; padding: 0.7rem; border-radius: 8px; width: 100%;'}),
        }
