
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from warehouse.models import Pallet, OccupancyHistory


class Command(BaseCommand):
    help = "Create and maintain a rolling 7-day warehouse occupancy history"

    def handle(self, *args, **options):
        today = timezone.localdate()

        with transaction.atomic():

            # Avoid duplicate snapshots if the scheduler runs twice today
            if OccupancyHistory.objects.filter(date=today).exists():
                self.stdout.write(
                    self.style.WARNING(
                        f"Snapshot already exists for {today}. No changes made."
                    )
                )
                return

            # Calculate current occupied storage locations
            occupied_count = (
                Pallet.objects.filter(
                    status=Pallet.Status.IN_WAREHOUSE,
                    location__location_type="STORAGE"
                )
                .values("location")
                .distinct()
                .count()
            )

            # Keep room for today's snapshot
            while OccupancyHistory.objects.count() >= 7:
                oldest_snapshot = OccupancyHistory.objects.order_by(
                    "date"
                ).first()

                oldest_snapshot.delete()

            # Create today's snapshot
            snapshot = OccupancyHistory.objects.create(
                date=today,
                occupied_count=occupied_count
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"Snapshot created for {snapshot.date}. "
                f"Occupied locations: {snapshot.occupied_count}. "
                f"Total history records: {OccupancyHistory.objects.count()}"
            )
        )
