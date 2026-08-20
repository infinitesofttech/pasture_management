from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):
    ROLE_CHOICES = [
        ("admin", "Admin"),
        ("user", "User"),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default="user")

    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()})"


class Paddock(models.Model):
    paddock_id = models.IntegerField(unique=True)
    paddock_name = models.CharField(max_length=100)
    area_ha = models.DecimalField(max_digits=10, decimal_places=2)
    irrigated = models.BooleanField(default=False)

    contact_name = models.CharField(max_length=100)
    contact_email = models.EmailField()
    contact_phone = models.CharField(max_length=30, blank=True)

    def __str__(self):
        return f"{self.paddock_id} - {self.paddock_name}"


class PastureMeasurement(models.Model):
    paddock = models.ForeignKey(
        Paddock,
        on_delete=models.CASCADE,
        related_name="measurements"
    )

    measurement_date = models.DateField()
    pasture_cover = models.DecimalField(
        max_digits=10,
        decimal_places=1
    )

    entered_by = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.paddock} - {self.pasture_cover}"