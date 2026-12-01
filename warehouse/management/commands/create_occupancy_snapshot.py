
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from warehouse.models import Pallet, OccupancyHistory


class Command(BaseCommand):
    help = "Create and maintain a rolling 7-day warehouse occupancy history"

    def handle(self, *args, **options):
        today = timezone.localdate()

        with transaction.atomic():

            # Calculate current occupied storage locations
            occupied_count = (
                Pallet.objects.filter(
                    status=Pallet.Status.IN_WAREHOUSE,
                    location__location_type="STORAGE",
                )
                .values("location")
                .distinct()
                .count()
            )

            # Create today's snapshot only if it doesn't already exist
            snapshot, created = OccupancyHistory.objects.get_or_create(
                date=today,
                defaults={"occupied_count": occupied_count},
            )

            if created:
                self.stdout.write(
                    self.style.SUCCESS(
                        f"Snapshot created for {today}. "
                        f"Occupied locations: {snapshot.occupied_count}"
                    )
                )
            else:
                self.stdout.write(
                    self.style.WARNING(
                        f"Snapshot already exists for {today}. "
                        "Preserving the existing snapshot."
                    )
                )

            # Retain only the latest seven snapshots
            while OccupancyHistory.objects.count() > 7:
                oldest_snapshot = OccupancyHistory.objects.order_by(
                    "date"
                ).first()

                oldest_snapshot.delete()

            self.stdout.write(
                self.style.SUCCESS(
                    f"Total history records: "
                    f"{OccupancyHistory.objects.count()}"
                )
            )
