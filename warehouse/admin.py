from django.contrib import admin
from .models import User, Location, Pallet, Shuttle

admin.site.register(User)
admin.site.register(Location)
admin.site.register(Pallet)
admin.site.register(Shuttle)