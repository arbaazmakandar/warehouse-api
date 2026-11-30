
from .models import Location, Pallet, Shuttle, OccupancyHistory, User
from .serializers import (
    LocationSerializer,
    UserSerializer,
    PalletSerializer,
    LoadPalletSerializer,
    UnloadPalletSerializer,
    ShuttleSerializer,
    OccupancyHistorySerializer,
)

from django.db import transaction, IntegrityError
from django.utils import timezone
from rest_framework import status
from rest_framework.exceptions import ValidationError, NotFound

from rest_framework import generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .permissions import IsAdminRole, IsAdminOrTechnician, IsAdminOrAuditor


#List all locations
class LocationListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    queryset = Location.objects.all()
    serializer_class = LocationSerializer

#Get the current logged in user
class WhoAmIView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = UserSerializer(request.user)

        return Response(serializer.data)

#List all pallets
class PalletListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    # Django uses a SQL JOIN to fetch the pallets and their related locations together.
    queryset = Pallet.objects.select_related("location").all()
    serializer_class = PalletSerializer



class LoadPalletView(APIView):
    permission_classes = [IsAuthenticated, IsAdminOrTechnician]

    def post(self, request):
        serializer = LoadPalletSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data

        try:
            with transaction.atomic():
                try:
                    location_code = data["location_code"]
                    location = Location.objects.select_for_update().get(
                        column=location_code[0].upper(),
                        row=int(location_code[1:])
                    )
                except (Location.DoesNotExist, ValueError, IndexError):
                    raise NotFound("Location not found.")

                if location.location_type != "STORAGE":
                    raise ValidationError({
                        "location_code": "Cannot load a pallet into a transfer location."
                    })

                if Pallet.objects.filter(
                    location=location,
                    status=Pallet.Status.IN_WAREHOUSE
                ).exists():
                    raise ValidationError({
                        "location_code": "This location is already occupied."
                    })



                pallet = Pallet.objects.filter(
                    pallet_number=data["pallet_number"]
                ).first()

                if pallet:
                    pallet.barcode = data["barcode"]
                    pallet.product_name = data["product_name"]
                    pallet.quantity = data["quantity"]
                    pallet.location = location
                    pallet.status = Pallet.Status.IN_WAREHOUSE
                    pallet.loaded_at = timezone.now()
                    pallet.unloaded_at = None
                    pallet.save()
                else:
                    pallet = Pallet.objects.create(
                        pallet_number=data["pallet_number"],
                        barcode=data["barcode"],
                        product_name=data["product_name"],
                        quantity=data["quantity"],
                        location=location,
                        status=Pallet.Status.IN_WAREHOUSE,
                        loaded_at=timezone.now(),
                        unloaded_at=None,
                    )

        except IntegrityError:
            raise ValidationError({
                "detail": "Pallet number or barcode already exists, or location is occupied."
            })

        return Response(
            {
                "message": "Pallet loaded successfully.",
                "pallet": PalletSerializer(pallet).data
            },
            status=status.HTTP_201_CREATED
        )


class UnloadPalletView(APIView):
    permission_classes = [IsAuthenticated, IsAdminOrTechnician]

    def post(self, request):
        serializer = UnloadPalletSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        location_code = serializer.validated_data["location_code"]

        with transaction.atomic():
            try:
                location = Location.objects.select_for_update().get(
                    column=location_code[0],
                    row=int(location_code[1:])
                )
            except (Location.DoesNotExist, ValueError):
                raise NotFound("Location not found.")

            if location.location_type != "STORAGE":
                raise ValidationError({
                    "location_code": "Only storage locations can be unloaded."
                })

            try:
                pallet = Pallet.objects.select_for_update().get(
                    location=location,
                    status=Pallet.Status.IN_WAREHOUSE
                )
            except Pallet.DoesNotExist:
                raise ValidationError({
                    "location_code": "No pallet is currently present at this location."
                })

            transfer_location = Location.objects.select_for_update().get(
                column="A",
                row=1,
                location_type="TRANSFER"
            )

            pallet.location = transfer_location
            pallet.status = Pallet.Status.UNLOADED
            pallet.unloaded_at = timezone.now()
            pallet.save()

        return Response(
            {
                "message": "Pallet unloaded successfully and returned to A1.",
                "pallet": PalletSerializer(pallet).data
            },
            status=status.HTTP_200_OK
        )


class ShuttleListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    queryset = Shuttle.objects.all()
    serializer_class = ShuttleSerializer


class WarehouseHistoryView(generics.ListAPIView):
    queryset = OccupancyHistory.objects.all().order_by("date")
    serializer_class = OccupancyHistorySerializer
    permission_classes = [IsAuthenticated, IsAdminOrAuditor]

class UserListCreateView(generics.ListCreateAPIView):
    queryset = User.objects.all().order_by("id")
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated, IsAdminRole]


class UserDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated, IsAdminRole]

    def perform_update(self, serializer):
        user = serializer.instance

        if user.id == self.request.user.id:
            if "role" in serializer.validated_data:
                raise ValidationError(
                    "You cannot change your own role."
                )

            if serializer.validated_data.get("is_active") is False:
                raise ValidationError(
                    "You cannot deactivate your own account."
                )

        serializer.save()

    def perform_destroy(self, instance):
        if instance.id == self.request.user.id:
            raise ValidationError(
                "You cannot delete your own account."
            )

        instance.delete()
