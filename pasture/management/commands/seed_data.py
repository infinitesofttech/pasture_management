from datetime import date
from decimal import Decimal

from django.core.management.base import BaseCommand

from pasture.models import Paddock, PastureMeasurement


PADDOCKS = [
    {
        "paddock_id": 101,
        "paddock_name": "North Field",
        "area_ha": Decimal("12.50"),
        "irrigated": True,
        "contact_name": "John Smith",
        "contact_email": "john.smith@example.com",
        "contact_phone": "0211234567",
    },
    {
        "paddock_id": 102,
        "paddock_name": "South Field",
        "area_ha": Decimal("15.00"),
        "irrigated": False,
        "contact_name": "Mary Brown",
        "contact_email": "mary.brown@example.com",
        "contact_phone": "0219876543",
    },
    {
        "paddock_id": 103,
        "paddock_name": "East Field",
        "area_ha": Decimal("10.50"),
        "irrigated": True,
        "contact_name": "David Wilson",
        "contact_email": "david.wilson@example.com",
        "contact_phone": "",
    },
    {
        "paddock_id": 104,
        "paddock_name": "West Field",
        "area_ha": Decimal("8.75"),
        "irrigated": False,
        "contact_name": "Sarah Lee",
        "contact_email": "sarah.lee@example.com",
        "contact_phone": "0215551234",
    },
    {
        "paddock_id": 105,
        "paddock_name": "Hill Paddock",
        "area_ha": Decimal("20.00"),
        "irrigated": False,
        "contact_name": "James Turner",
        "contact_email": "james.turner@example.com",
        "contact_phone": "0216667890",
    },
]

MEASUREMENTS = [
    (101, date(2026, 7, 10), Decimal("2510.5"), "Aroha Ngata"),
    (101, date(2026, 7, 25), Decimal("2700.0"), "Raj Patel"),
    (101, date(2026, 8, 1), Decimal("2850.5"), "Aroha Ngata"),
    (101, date(2026, 8, 10), Decimal("2600.0"), "Raj Patel"),

    (102, date(2026, 7, 12), Decimal("1600.0"), "Raj Patel"),
    (102, date(2026, 7, 28), Decimal("1700.0"), "Raj Patel"),
    (102, date(2026, 8, 8), Decimal("1550.0"), "Aroha Ngata"),

    (104, date(2026, 7, 15), Decimal("3200.0"), "Aroha Ngata"),
    (104, date(2026, 8, 5), Decimal("3400.0"), "Raj Patel"),

    (105, date(2026, 7, 20), Decimal("1200.0"), "Raj Patel"),
    (105, date(2026, 8, 3), Decimal("1100.0"), "Aroha Ngata"),
]


class Command(BaseCommand):

    help = "Load sample paddock and measurement data"

    def handle(self, *args, **options):

        created_paddocks = 0
        for data in PADDOCKS:
            obj, created = Paddock.objects.get_or_create(
                paddock_id=data["paddock_id"],
                defaults=data,
            )
            if created:
                created_paddocks += 1

        self.stdout.write(
            self.style.SUCCESS(f"Paddocks: {created_paddocks} created")
        )

        created_measurements = 0
        for paddock_id, measurement_date, pasture_cover, entered_by in MEASUREMENTS:
            paddock = Paddock.objects.get(paddock_id=paddock_id)
            obj, created = PastureMeasurement.objects.get_or_create(
                paddock=paddock,
                measurement_date=measurement_date,
                pasture_cover=pasture_cover,
                entered_by=entered_by,
            )
            if created:
                created_measurements += 1

        self.stdout.write(
            self.style.SUCCESS(f"Measurements: {created_measurements} created")
        )
