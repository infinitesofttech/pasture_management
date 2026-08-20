from django.contrib import admin
from .models import Paddock, PastureMeasurement, UserProfile


@admin.register(Paddock)
class PaddockAdmin(admin.ModelAdmin):
    list_display = (
        "paddock_id",
        "paddock_name",
        "area_ha",
        "irrigated",
        "contact_name",
    )


@admin.register(PastureMeasurement)
class PastureMeasurementAdmin(admin.ModelAdmin):
    list_display = (
        "paddock",
        "measurement_date",
        "pasture_cover",
        "entered_by",
    )


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "role",
    )
    list_filter = ("role",)