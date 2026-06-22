from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Order, Review, Profile


class RegisterForm(UserCreationForm):
    first_name = forms.CharField(label="Ism", max_length=100, widget=forms.TextInput(attrs={"class": "form-control"}))
    last_name = forms.CharField(label="Familiya", max_length=100, widget=forms.TextInput(attrs={"class": "form-control"}))
    email = forms.EmailField(label="Email", widget=forms.EmailInput(attrs={"class": "form-control"}))
    phone = forms.CharField(label="Telefon", max_length=20, widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "+998 90 123 45 67"}))
    username = forms.CharField(label="Login", max_length=150, widget=forms.TextInput(attrs={"class": "form-control"}))
    password1 = forms.CharField(label="Parol", widget=forms.PasswordInput(attrs={"class": "form-control"}))
    password2 = forms.CharField(label="Parolni tasdiqlang", widget=forms.PasswordInput(attrs={"class": "form-control"}))

    class Meta:
        model = User
        fields = ["first_name", "last_name", "username", "email", "password1", "password2"]

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
            Profile.objects.create(user=user, phone=self.cleaned_data["phone"])
        return user


class LoginForm(forms.Form):
    username = forms.CharField(label="Login yoki Email")
    password = forms.CharField(label="Parol", widget=forms.PasswordInput)


class ProfileForm(forms.ModelForm):
    first_name = forms.CharField(label="Ism", max_length=100, widget=forms.TextInput(attrs={"class": "form-control"}))
    last_name = forms.CharField(label="Familiya", max_length=100, widget=forms.TextInput(attrs={"class": "form-control"}))
    email = forms.EmailField(label="Email", widget=forms.EmailInput(attrs={"class": "form-control"}))

    class Meta:
        model = Profile
        fields = ["phone", "address"]
        widgets = {
            "phone": forms.TextInput(attrs={"class": "form-control"}),
            "address": forms.TextInput(attrs={"class": "form-control"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.user_id:
            self.fields["first_name"].initial = self.instance.user.first_name
            self.fields["last_name"].initial = self.instance.user.last_name
            self.fields["email"].initial = self.instance.user.email

    def save(self, commit=True):
        profile = super().save(commit=False)
        if commit:
            profile.user.first_name = self.cleaned_data["first_name"]
            profile.user.last_name = self.cleaned_data["last_name"]
            profile.user.email = self.cleaned_data["email"]
            profile.user.save()
            profile.save()
        return profile


class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = [
            "full_name", "phone", "region", "district", "address",
            "comment", "delivery_type", "payment_type", "promo_code",
        ]
        widgets = {
            "full_name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Ismingiz"}),
            "phone": forms.TextInput(attrs={"class": "form-control", "placeholder": "+998 90 123 45 67"}),
            "region": forms.TextInput(attrs={"class": "form-control", "placeholder": "Viloyat"}),
            "district": forms.TextInput(attrs={"class": "form-control", "placeholder": "Tuman"}),
            "address": forms.TextInput(attrs={"class": "form-control", "placeholder": "Manzil"}),
            "comment": forms.Textarea(attrs={"class": "form-control", "rows": 2, "placeholder": "Izoh (ixtiyoriy)"}),
            "delivery_type": forms.RadioSelect,
            "payment_type": forms.RadioSelect,
            "promo_code": forms.TextInput(attrs={"class": "form-control", "placeholder": "Promo kod"}),
        }


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ["rating", "comment"]
        widgets = {
            "rating": forms.Select(choices=[(i, f"{i} ★") for i in range(1, 6)], attrs={"class": "form-select"}),
            "comment": forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Fikringizni yozing..."}),
        }


class ContactForm(forms.Form):
    name = forms.CharField(label="Ism", max_length=100, widget=forms.TextInput(attrs={"class": "form-control"}))
    phone = forms.CharField(label="Telefon", max_length=20, widget=forms.TextInput(attrs={"class": "form-control"}))
    message = forms.CharField(label="Xabar", widget=forms.Textarea(attrs={"class": "form-control", "rows": 4}))
