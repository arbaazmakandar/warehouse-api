from django.urls import path
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenBlacklistView,
    TokenRefreshView,
)

from .views import (
LocationListView,
WhoAmIView,
PalletListView,
LoadPalletView,
UnloadPalletView,
ShuttleListView,
WarehouseHistoryView,
UserListCreateView,
UserDetailView,
)


urlpatterns = [
path("auth/token/refresh/",TokenRefreshView.as_view(),name="token-refresh"),
path("auth/login/", TokenObtainPairView.as_view(), name="login"),
path("auth/logout/", TokenBlacklistView.as_view(), name="logout"),
path("auth/who-am-i/", WhoAmIView.as_view(), name="who-am-i"),
path("locations/", LocationListView.as_view(), name="location-list"),
path("pallets/", PalletListView.as_view(), name="pallet-list"),
path("pallets/load/", LoadPalletView.as_view(), name="pallet-load"),
path("pallets/unload/", UnloadPalletView.as_view(), name="pallet-unload"),
path("shuttle/", ShuttleListView.as_view(), name="shuttle-list"),
path("warehouse_history/", WarehouseHistoryView.as_view(),name="warehouse-history"),
path("users/", UserListCreateView.as_view(), name="user-list-create"),
path("users/<int:pk>/", UserDetailView.as_view(), name="user-detail"),
]
