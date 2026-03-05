from django.contrib import admin
from django.utils.html import format_html
from .models import (
    OwnerRegistration,
    Property,
    HostelDetails,
    ApartmentDetails,
    CommercialDetails,
)


# ===============================
# OWNER REGISTRATION ADMIN
# ===============================
class OwnerRegistrationAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'email', 'phone', 'identity_proof', 'created_at')
    search_fields = ('name', 'email', 'phone')
    readonly_fields = ('id', 'created_at')
    ordering = ('-created_at',)

    fieldsets = (
        ('Personal Information', {
            'fields': ('id', 'name', 'email', 'phone', 'password', 'identity_proof')
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )


# ===============================
# PROPERTY MEDIA INLINE
# ===============================
# PropertyMedia removed — images are now stored on detail models.


# ===============================
# HOSTEL DETAILS INLINE
# ===============================
class HostelDetailsInline(admin.StackedInline):
    model = HostelDetails
    extra = 0
    fields = ('hostel_name', 'hostel_type', 'rooms', 'beds', 'sharing', 'facilities')


# ===============================
# APARTMENT DETAILS INLINE
# ===============================
class ApartmentDetailsInline(admin.StackedInline):
    model = ApartmentDetails
    extra = 0
    fields = ('apartment_name', 'bhk', 'tenant_type', 'facilities', 'flat_number', 'flat_count')


# ===============================
# COMMERCIAL DETAILS INLINE
# ===============================
class CommercialDetailsInline(admin.StackedInline):
    model = CommercialDetails
    extra = 0
    fields = ('property_name', 'usage', 'area', 'facilities', 'floors_data')


# ===============================
# PROPERTY ADMIN
# ===============================
class PropertyAdmin(admin.ModelAdmin):
    list_display = ('id', 'owner', 'stay_type', 'location', 'floors', 'created_at')
    list_filter = ('stay_type', 'created_at')
    search_fields = ('location', 'owner__name', 'owner__email')
    readonly_fields = ('id', 'created_at')
    ordering = ('-created_at',)
    
    fieldsets = (
        ('Owner & Property Type', {
            'fields': ('id', 'owner', 'stay_type')
        }),
        ('Location & Bank Details', {
            'fields': ('location', 'floors', 'bank_name', 'ifsc', 'account_no')
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    inlines = [
        HostelDetailsInline,
        ApartmentDetailsInline,
        CommercialDetailsInline,
    ]


# ===============================
# HOSTEL DETAILS ADMIN
# ===============================
class HostelDetailsAdmin(admin.ModelAdmin):
    list_display = ('hostel_name', 'hostel_type', 'property', 'rooms', 'beds')
    list_filter = ('hostel_type',)
    search_fields = ('hostel_name', 'property__owner__name')
    readonly_fields = ('property',)


# ===============================
# APARTMENT DETAILS ADMIN
# ===============================
class ApartmentDetailsAdmin(admin.ModelAdmin):
    list_display = ('apartment_name', 'bhk', 'tenant_type', 'property', 'flat_count')
    list_filter = ('tenant_type', 'bhk')
    search_fields = ('apartment_name', 'property__owner__name')
    readonly_fields = ('property',)


# ===============================
# COMMERCIAL DETAILS ADMIN
# ===============================
class CommercialDetailsAdmin(admin.ModelAdmin):
    list_display = ('property_name', 'usage', 'area', 'property')
    list_filter = ('usage',)
    search_fields = ('property_name', 'property__owner__name')
    readonly_fields = ('property',)


# PropertyMedia admin removed.


# ===============================
# REGISTER ALL ADMINS
# ===============================
admin.site.register(OwnerRegistration, OwnerRegistrationAdmin)
admin.site.register(Property, PropertyAdmin)
admin.site.register(HostelDetails, HostelDetailsAdmin)
admin.site.register(ApartmentDetails, ApartmentDetailsAdmin)
admin.site.register(CommercialDetails, CommercialDetailsAdmin)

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