from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import *


admin.site.register(OwnerRegistration)
admin.site.register(Property)
admin.site.register(HostelDetails)
admin.site.register(ApartmentDetails)
admin.site.register(CommercialDetails)
admin.site.register(PropertyMedia)
# admin.site.register(FloorRoomBed)#
# from django.contrib import admin

# from .models import (
#     OwnerRegistration,
#     Registration,
#     HomePic,
#     Floor,
#     Room,
#     Flat,
#     CommercialSpace
# )

# # ===============================
# # Owner Registration
# # ===============================
# class OwnerRegistrationAdmin(admin.ModelAdmin):
#     list_display = ('id', 'name', 'email', 'phone', 'created_at')
#     search_fields = ('name', 'email', 'phone')
#     readonly_fields = ('created_at',)

# admin.site.register(OwnerRegistration, OwnerRegistrationAdmin)


# # ===============================
# # Registration (Property)
# # ===============================
# class RegistrationAdmin(admin.ModelAdmin):
#     list_display = ('id', 'owner', 'stay_type', 'location', 'wifi', 'parking', 'created_at')
#     list_filter = ('stay_type', 'wifi', 'parking')
#     search_fields = ('location', 'owner__name')
#     readonly_fields = ('created_at', 'updated_at')

# admin.site.register(Registration, RegistrationAdmin)


# # ===============================
# # Home Pictures
# # ===============================
# class HomePicAdmin(admin.ModelAdmin):
#     list_display = ('id', 'file', 'caption', 'uploaded_at')
#     readonly_fields = ('uploaded_at',)

# admin.site.register(HomePic, HomePicAdmin)


# # ===============================
# # Floor
# # ===============================
# class FloorAdmin(admin.ModelAdmin):
#     list_display = ('id', 'registration', 'floor_no', 'created_at')
#     list_filter = ('floor_no',)

# admin.site.register(Floor, FloorAdmin)


# # ===============================
# # Room
# # ===============================
# class RoomAdmin(admin.ModelAdmin):
#     list_display = ('id', 'floor', 'room_no', 'beds', 'created_at')
#     list_filter = ('beds',)

# admin.site.register(Room, RoomAdmin)


# # ===============================
# # Flat
# # ===============================
# class FlatAdmin(admin.ModelAdmin):
#     list_display = ('id', 'floor', 'flat_no', 'bhk', 'created_at')
#     list_filter = ('bhk',)

# admin.site.register(Flat, FlatAdmin)


# # ===============================
# # Commercial Space
# # ===============================
# class CommercialSpaceAdmin(admin.ModelAdmin):
#     list_display = ('id', 'floor', 'area', 'usage_type', 'created_at')
#     list_filter = ('usage_type',)

# admin.site.register(CommercialSpace, CommercialSpaceAdmin)