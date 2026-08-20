import re

from django import forms
from django.contrib.auth.models import User

from .models import PastureMeasurement, Paddock, UserProfile


class PaddockForm(forms.ModelForm):
    class Meta:
        model = Paddock
        fields = [
            "paddock_id",
            "paddock_name",
            "area_ha",
            "irrigated",
            "contact_name",
            "contact_email",
            "contact_phone",
        ]

        widgets = {
            "paddock_id": forms.NumberInput(attrs={
                "class": "form-control",
                "placeholder": "Enter paddock ID",
                "min": "1",
            }),

            "paddock_name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter paddock name",
                "maxlength": "100",
            }),

            "area_ha": forms.NumberInput(attrs={
                "class": "form-control",
                "placeholder": "Enter area in hectares",
                "step": "0.01",
                "min": "0.01",
            }),

            "irrigated": forms.CheckboxInput(attrs={
                "class": "form-check-input",
            }),

            "contact_name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter contact name",
                "maxlength": "100",
            }),

            "contact_email": forms.EmailInput(attrs={
                "class": "form-control",
                "placeholder": "Enter contact email",
            }),

            "contact_phone": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter contact phone (optional)",
            }),
        }

    def clean_paddock_id(self):
        value = self.cleaned_data.get("paddock_id")
        if value is not None and value < 1:
            raise forms.ValidationError("Paddock ID must be a positive whole number.")
        return value

    def clean_paddock_name(self):
        value = self.cleaned_data.get("paddock_name", "").strip()
        if not value:
            raise forms.ValidationError("Paddock name is required.")
        if len(value) < 2:
            raise forms.ValidationError("Paddock name must be at least 2 characters long.")
        return value

    def clean_area_ha(self):
        value = self.cleaned_data.get("area_ha")
        if value is not None:
            if value <= 0:
                raise forms.ValidationError("Area must be greater than zero.")
            if value > 100000:
                raise forms.ValidationError("Area seems unreasonably large. Please check the value.")
        return value

    def clean_contact_name(self):
        value = self.cleaned_data.get("contact_name", "").strip()
        if not value:
            raise forms.ValidationError("Contact name is required.")
        if len(value) < 2:
            raise forms.ValidationError("Contact name must be at least 2 characters long.")
        return value

    def clean_contact_email(self):
        value = self.cleaned_data.get("contact_email", "").strip()
        if not value:
            raise forms.ValidationError("Contact email is required.")
        email_regex = r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$"
        if not re.match(email_regex, value):
            raise forms.ValidationError("Enter a valid email address (e.g. user@example.com).")
        return value.lower()

    def clean_contact_phone(self):
        value = self.cleaned_data.get("contact_phone", "").strip()
        if value:
            digits_only = re.sub(r"[\s\-\+\(\)]", "", value)
            if not digits_only.isdigit():
                raise forms.ValidationError("Phone number must contain only digits, spaces, dashes, or plus signs.")
            if len(digits_only) < 7:
                raise forms.ValidationError("Phone number must be at least 7 digits long.")
            if len(digits_only) > 15:
                raise forms.ValidationError("Phone number must not exceed 15 digits.")
        return value


class PastureMeasurementForm(forms.ModelForm):

    class Meta:

        model = PastureMeasurement

        fields = [
            "paddock",
            "measurement_date",
            "pasture_cover",
            "entered_by",
        ]

        widgets = {
            "measurement_date": forms.DateInput(
                attrs={
                    "type": "date",
                    "class": "form-control",
                }
            ),
            "paddock": forms.Select(attrs={
                "class": "form-control",
            }),
            "pasture_cover": forms.NumberInput(attrs={
                "class": "form-control",
                "placeholder": "Enter pasture cover value",
                "min": "500",
                "max": "5000",
                "step": "0.1",
            }),
            "entered_by": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter your name",
                "maxlength": "100",
            }),
        }

    def clean_pasture_cover(self):

        value = self.cleaned_data.get("pasture_cover")

        if value is None:
            raise forms.ValidationError("Pasture cover is required.")

        if value < 500:
            raise forms.ValidationError(
                "Pasture measurement cannot be below 500 kg DM/ha."
            )

        if value > 5000:
            raise forms.ValidationError(
                "Pasture measurement cannot be above 5000 kg DM/ha."
            )

        return value

    def clean_measurement_date(self):
        value = self.cleaned_data.get("measurement_date")
        if value is None:
            raise forms.ValidationError("Measurement date is required.")
        return value

    def clean_entered_by(self):
        value = self.cleaned_data.get("entered_by", "").strip()
        if not value:
            raise forms.ValidationError("Please enter the name of the person who recorded this measurement.")
        if len(value) < 2:
            raise forms.ValidationError("Name must be at least 2 characters long.")
        return value


class RegistrationForm(forms.Form):

    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Choose a username",
            "maxlength": "150",
        }),
    )

    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            "class": "form-control",
            "placeholder": "Enter your email",
        }),
    )

    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            "class": "form-control",
            "placeholder": "Create a password",
        }),
    )

    password_confirm = forms.CharField(
        label="Confirm Password",
        widget=forms.PasswordInput(attrs={
            "class": "form-control",
            "placeholder": "Confirm your password",
        }),
    )

    role = forms.ChoiceField(
        choices=UserProfile.ROLE_CHOICES,
        initial="user",
        widget=forms.Select(attrs={
            "class": "form-control",
        }),
    )

    def clean_username(self):
        value = self.cleaned_data.get("username", "").strip()
        if not value:
            raise forms.ValidationError("Username is required.")
        if len(value) < 3:
            raise forms.ValidationError("Username must be at least 3 characters long.")
        if not re.match(r"^[a-zA-Z0-9_]+$", value):
            raise forms.ValidationError("Username can only contain letters, numbers, and underscores.")
        if User.objects.filter(username=value).exists():
            raise forms.ValidationError("This username is already taken.")
        return value

    def clean_email(self):
        value = self.cleaned_data.get("email", "").strip()
        if not value:
            raise forms.ValidationError("Email is required.")
        email_regex = r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$"
        if not re.match(email_regex, value):
            raise forms.ValidationError("Enter a valid email address (e.g. user@example.com).")
        if User.objects.filter(email=value).exists():
            raise forms.ValidationError("This email is already registered.")
        return value.lower()

    def clean_password(self):
        value = self.cleaned_data.get("password", "")
        if not value:
            raise forms.ValidationError("Password is required.")
        if len(value) < 8:
            raise forms.ValidationError("Password must be at least 8 characters long.")
        return value

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        password_confirm = cleaned_data.get("password_confirm")
        if password and password_confirm and password != password_confirm:
            self.add_error("password_confirm", "Passwords do not match.")
        return cleaned_data

    def save(self):
        user = User.objects.create_user(
            username=self.cleaned_data["username"],
            email=self.cleaned_data["email"],
            password=self.cleaned_data["password"],
        )
        UserProfile.objects.create(
            user=user,
            role=self.cleaned_data["role"],
        )
        return user
