import re

from django import forms

from .models import PastureMeasurement, Paddock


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
