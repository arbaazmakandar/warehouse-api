
import os
from datetime import timedelta

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from warehouse.models import (
    User,
    Location,
    Pallet,
    Shuttle,
    OccupancyHistory,
)


class Command(BaseCommand):
    help = "Create reproducible demo data without deleting existing operational data"

    @transaction.atomic
    def handle(self, *args, **options):

        # 1. Read demo credentials from environment variables
        demo_users = [
            (
                os.environ.get("EVAL_ADMIN_USERNAME"),
                "ADMIN",
                "EVAL_ADMIN_PASSWORD",
            ),
            (
                os.environ.get("EVAL_AUDITOR_USERNAME"),
                "AUDITOR",
                "EVAL_AUDITOR_PASSWORD",
            ),
            (
                os.environ.get("EVAL_TECHNICIAN_USERNAME"),
                "TECHNICIAN",
                "EVAL_TECHNICIAN_PASSWORD",
            ),
        ]

        for username, role, password_variable in demo_users:
            if not username:
                raise CommandError(
                    f"Missing username environment variable for role {role}"
                )

            password = os.environ.get(password_variable)

            if not password:
                raise CommandError(
                    f"Missing environment variable: {password_variable}"
                )

            if not 12 <= len(password) <= 128 or any(c.isspace() for c in password):
                raise CommandError(
                    f"{password_variable} must contain 12–128 characters "
                    "and no whitespace."
                )

        # 2. Create all warehouse locations
        for column in "ABCDE":
            for row in range(1, 6):
                code = f"{column}{row}"
                location_type = "TRANSFER" if code == "A1" else "STORAGE"

                Location.objects.get_or_create(
                    column=column,
                    row=row,
                    defaults={"location_type": location_type},
                )

        self.stdout.write(self.style.SUCCESS("Warehouse locations verified."))

        # 3. Create or update demo users
        for username, role, password_variable in demo_users:
            user, created = User.objects.update_or_create(
                username=username,
                defaults={
                    "role": role,
                    "is_active": True,
                },
            )

            # Keep the demo role and password reproducible
            user.role = role
            user.is_active = True
            user.set_password(os.environ[password_variable])
            user.save()

            action = "Created" if created else "Updated"
            self.stdout.write(f"{action} demo user: {username}")

        # 4. Create demo shuttles without duplicating them
        demo_shuttles = [
            ("DEMO-SHUTTLE-01", "MOVING", 85),
            ("DEMO-SHUTTLE-02", "MOVING", 50),
            ("DEMO-SHUTTLE-03", "LOADING", 99),
            ("DEMO-SHUTTLE-04", "LOADING", 70),
            ("DEMO-SHUTTLE-05", "MAINTENANCE", 25),
            ("DEMO-SHUTTLE-06", "UNLOADING", 35),
            ("DEMO-SHUTTLE-07", "MAINTENANCE", 80),
            ("DEMO-SHUTTLE-08", "IDLE", 95),
        ]

        for identifier, status, battery in demo_shuttles:
            shuttle, created = Shuttle.objects.update_or_create(
                identifier=identifier,
                defaults={
                    "status": status,
                    "battery_percentage": battery,
                },
            )

        self.stdout.write(
            f"{'Created' if created else 'Existing'} demo shuttle: "
            f"{shuttle.identifier}"
        )

        # 5. Create five demo pallets in available locations
        demo_pallets = [
            ("DEMO-PLT-001", "DEMO-BC-001", "Electronics", 50, "B1"),
            ("DEMO-PLT-002", "DEMO-BC-002", "Furniture", 30, "B2"),
            ("DEMO-PLT-003", "DEMO-BC-003", "Clothing", 100, "C1"),
            ("DEMO-PLT-004", "DEMO-BC-004", "Food Products", 75, "C2"),
            ("DEMO-PLT-005", "DEMO-BC-005", "Automobile Parts", 40, "D1"),
            ("DEMO-PLT-006", "DEMO-BC-006", "Industrial Equipment", 60, "B3"),
            ("DEMO-PLT-007", "DEMO-BC-007", "Raw Materials", 120, "D2"),
            ("DEMO-PLT-008", "DEMO-BC-008", "Packaging Materials", 80, "D3"),
            ("DEMO-PLT-009", "DEMO-BC-009", "Consumer Electronics", 45, "E1"),
            ("DEMO-PLT-010", "DEMO-BC-010", "Medical Supplies", 35, "E2"),
            ("DEMO-PLT-011", "DEMO-BC-011", "Sports Equipment", 55, "E3"),
            ("DEMO-PLT-012", "DEMO-BC-012", "Automotive Components", 90, "E4"),
        ]

        for pallet_number, barcode, product_name, quantity, location_code in demo_pallets:

            existing = Pallet.objects.filter(
                pallet_number=pallet_number
            ).first()

            if existing:
                self.stdout.write(
                    f"Preserving existing pallet: {pallet_number}"
                )
                continue

            if Pallet.objects.filter(barcode=barcode).exists():
                self.stdout.write(
                    self.style.WARNING(
                        f"Skipping {pallet_number}: barcode already exists."
                    )
                )
                continue

            column = location_code[0]
            row = int(location_code[1:])

            location = Location.objects.get(
                column=column,
                row=row,
            )

            occupied = Pallet.objects.filter(
                location=location,
                status=Pallet.Status.IN_WAREHOUSE,
            ).exists()

            if occupied:
                self.stdout.write(
                    self.style.WARNING(
                        f"Skipping {pallet_number}: {location_code} is occupied."
                    )
                )
                continue

            Pallet.objects.update_or_create(
                pallet_number=pallet_number,
                barcode=barcode,
                product_name=product_name,
                quantity=quantity,
                location=location,
                status=Pallet.Status.IN_WAREHOUSE,
                loaded_at=timezone.now(),
            )

            self.stdout.write(
                f"Created demo pallet: {pallet_number} at {location_code}"
            )

        # 6. Create seven days of sample history
        today = timezone.localdate()

        sample_occupancy = [0, 12, 14, 15, 17, 18, 5]

        # Clear existing occupancy history to avoid duplication
        OccupancyHistory.objects.all().delete()

        for days_ago, occupied_count in enumerate(sample_occupancy):
            snapshot_date = today - timedelta(days=days_ago)

            # Today's value must reflect the actual warehouse state
            if snapshot_date == today:
                occupied_count = Pallet.objects.filter(status=Pallet.Status.IN_WAREHOUSE).count()

            OccupancyHistory.objects.get_or_create(
                date=snapshot_date,
                occupied_count=occupied_count,
            )

        self.stdout.write(
            self.style.SUCCESS(
                "Demo data seeding completed successfully."
            )
        )
