
from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password

from .models import (
    User,
    Location,
    Pallet,
    Shuttle,
    OccupancyHistory,
)


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(

        # Passwords will not be included in GET
        write_only=True,
        # This means the password must be provided when creating a user through this serializer.
        required=True,
        validators=[validate_password]
    )

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "password",
            "is_active",
            "role",
        ]
        read_only_fields = ["id"]


# Uppercase to the incoming role value in JSON
    def to_internal_value(self, data):
        data = data.copy()

        if "role" in data and isinstance(data["role"], str):
            data["role"] = data["role"].upper()

        return super().to_internal_value(data)

    def create(self, validated_data):
        password = validated_data.pop("password")
        return User.objects.create_user(
            password=password,
            **validated_data
        )

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)

        for attribute, value in validated_data.items():
            setattr(instance, attribute, value)

        if password:
            instance.set_password(password)

        instance.save()
        return instance



class LocationSerializer(serializers.ModelSerializer):

    code = serializers.ReadOnlyField()
    is_occupied = serializers.SerializerMethodField()

    class Meta:
        model = Location
        fields = [
            "id",
            "code",
            "row",
            "column",
            "location_type",
            "is_occupied",
        ]

    def get_is_occupied(self, obj):
        return obj.pallets.filter(
            status=Pallet.Status.IN_WAREHOUSE
        ).exists()


class PalletSerializer(serializers.ModelSerializer):

    location_code = serializers.CharField(
        source="location.code",
        read_only=True
    )

    class Meta:
        model = Pallet
        fields = [
            "id",
            "pallet_number",
            "barcode",
            "product_name",
            "quantity",
            "location_code",
            "status",
            "loaded_at",
            "unloaded_at",
        ]
        read_only_fields = [
            "id",
            "status",
            "loaded_at",
            "unloaded_at",
        ]

class LoadPalletSerializer(serializers.Serializer):
    pallet_number = serializers.CharField(max_length=50)
    barcode = serializers.CharField(max_length=100)
    product_name = serializers.CharField(max_length=200)
    quantity = serializers.IntegerField(min_value=1)
    location_code = serializers.CharField(max_length=2)

    def validate_pallet_number(self, value):
        existing_pallet = Pallet.objects.filter(
            pallet_number=value
        ).first()

        if existing_pallet:
            if existing_pallet.status == Pallet.Status.IN_WAREHOUSE:
                raise serializers.ValidationError(
                    "This pallet is already in the warehouse."
                )

            self.existing_pallet = existing_pallet

        return value

    def validate_barcode(self, value):
        existing_barcode = Pallet.objects.filter(
            barcode=value
        ).first()

        if existing_barcode:
            if (
                existing_barcode.pallet_number
                != self.initial_data.get("pallet_number")
            ):
                raise serializers.ValidationError(
                    "This barcode already belongs to another pallet."
                )

        existing_pallet = getattr(self, "existing_pallet", None)

        if existing_pallet and existing_pallet.barcode != value:
            raise serializers.ValidationError(
                "This unloaded pallet must be reloaded using its original barcode."
            )

        return value

    def validate_location_code(self, value):
        value = value.upper()

        if len(value) != 2:
            raise serializers.ValidationError(
                "Location code must be in the format 'B2' or 'C1'."
            )

        column = value[0]
        row = value[1]

        if column not in ["A", "B", "C", "D", "E"] or row not in "12345":
            raise serializers.ValidationError(
                "Invalid location code."
            )

        try:
            location = Location.objects.get(
                column=column,
                row=int(row),
            )
        except Location.DoesNotExist:
            raise serializers.ValidationError(
                "Location does not exist."
            )

        if location.location_type == "TRANSFER":
                raise serializers.ValidationError(
                "Cannot load a pallet into the transfer location."
            )

        if Pallet.objects.filter(
            location=location,
            status=Pallet.Status.IN_WAREHOUSE,
        ).exists():
            raise serializers.ValidationError(
                "This location is already occupied."
            )

        return value

class UnloadPalletSerializer(serializers.Serializer):
    location_code = serializers.CharField(max_length=2)

class ShuttleSerializer(serializers.ModelSerializer):

    class Meta:
        model = Shuttle
        fields = [
            "identifier",
            "status",
            "battery_percentage",
        ]

class OccupancyHistorySerializer(serializers.ModelSerializer):

    class Meta:
        model = OccupancyHistory
        fields = [
            "date",
            "occupied_count",
        ]
