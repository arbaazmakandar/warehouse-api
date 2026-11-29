
from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password

from .models import (
    User,
    Location,
    Pallet,
    Shuttle,
    OccupancyHistory,
    User,
)




class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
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
        read_only=True,
        allow_null=True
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
