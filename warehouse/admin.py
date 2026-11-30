from django.contrib import admin
from .models import User, Location, Pallet, Shuttle, OccupancyHistory

admin.site.register(User)
admin.site.register(Location)
admin.site.register(Pallet)
admin.site.register(Shuttle)
admin.site.register(OccupancyHistory)