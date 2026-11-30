
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models import Q
from django.core.validators import MinValueValidator, MaxValueValidator


class User(AbstractUser):
# Abstract user is a predefined class, common user fields are inherited
    ROLE = [
        ("ADMIN", "Admin"),
        ("AUDITOR", "Auditor"),
        ("TECHNICIAN", "Technician"),
    ]

    role = models.CharField(
        max_length=20,
        choices=ROLE,
        default="ADMIN"
    )


class Location(models.Model):

    LOCATION_TYPES = [
        ("STORAGE", "Storage"),
        ("TRANSFER", "Transfer"),
    ]

    COLUMN_CHOICES = [
        ("A", "A"),
        ("B", "B"),
        ("C", "C"),
        ("D", "D"),
        ("E", "E"),
    ]

    row = models.PositiveSmallIntegerField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(5)
        ]
    )

    column = models.CharField(
        max_length=1,
        choices=COLUMN_CHOICES
    )

    location_type = models.CharField(
        max_length=20,
        choices=LOCATION_TYPES
    )

# Meta is used for configuration
    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["row", "column"],
                name="unique_warehouse_location"
            )
        ]
        ordering = ["row", "column"]

#@property Used for calculation
    @property
    def code(self):
        return f"{self.column}{self.row}"

    def __str__(self):
        return self.code


class Pallet(models.Model):

    class Status(models.TextChoices):
        IN_WAREHOUSE = "IN_WAREHOUSE", "In Warehouse"
        UNLOADED = "UNLOADED", "Unloaded"

    id = models.AutoField(primary_key=True)

    pallet_number = models.CharField(
    max_length=50,
    unique=True
    )

    barcode = models.CharField(
        max_length=100,
        unique=True
    )

    product_name = models.CharField(
        max_length=200
    )

    quantity = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )


# If a Location is being referenced by a Pallet, Django prevents that Location from being deleted.
    location = models.ForeignKey(
        Location,
        on_delete=models.PROTECT,
        related_name="pallets"
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.UNLOADED
    )

    loaded_at = models.DateTimeField(
        null=True,
        blank=True
    )

    unloaded_at = models.DateTimeField(
        null=True,
        blank=True
    )
# A warehouse location can have only ONE pallet whose status is IN_WAREHOUSE. except for A1 which has UNLOADED status
    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["location"],
                condition=Q(status="IN_WAREHOUSE",location__isnull=False),
                name="unique_pallet_per_location"
            )
        ]

    def __str__(self):
        return f"Pallet {self.pallet_number} - {self.product_name}"


class Shuttle(models.Model):

    STATUS_CHOICES = [
        ("IDLE", "Idle"),
        ("MOVING", "Moving"),
        ("LOADING", "Loading"),
        ("UNLOADING", "Unloading"),
        ("MAINTENANCE", "Maintenance"),
    ]

    identifier = models.CharField(
        max_length=50,
        primary_key=True
    )

    status = models.CharField(
        max_length=30,
        choices=STATUS_CHOICES,
        default="IDLE"
    )

    battery_percentage = models.PositiveSmallIntegerField(
        default=100,
        validators=[
            MinValueValidator(0),
            MaxValueValidator(100)
        ]
    )

    def __str__(self):
        return self.identifier


class OccupancyHistory(models.Model):

    date = models.DateField(
        primary_key=True
    )

    occupied_count = models.PositiveSmallIntegerField(
        validators=[
            MinValueValidator(0),
            MaxValueValidator(24)
        ]
    )

    def __str__(self):
        return f"{self.date} - {self.occupied_count} occupied"
