# from django.db import models
# import json

# # Choice definitions
# STAY_TYPE_CHOICES = [
#     ('hostel', 'Hostel'),
#     ('apartment', 'Apartment'),
#     ('commercial', 'Commercial'),
# ]

# HOSTEL_TYPE_CHOICES = [
#     ('boys', 'Boys'),
#     ('girls', 'Girls'),
#     ('coed', 'Co-ed'),
#     ('family', 'Family'),
# ]

# TENANT_TYPE_CHOICES = [
#     ('bachelors', 'Bachelors'),
#     ('family', 'Family'),
#     ('students', 'Students'),
# ]

# USAGE_CHOICES = [
#     ('retail', 'Retail'),
#     ('office', 'Office'),
#     ('warehouse', 'Warehouse'),
#     ('studio', 'Studio'),
#     ('other', 'Other'),
# ]

# class OwnerRegistration(models.Model):
#     name = models.CharField(max_length=150)  # username
#     email = models.EmailField(unique=True)   # email
#     phone = models.CharField(max_length=15)  # phone number
#     password = models.CharField(max_length=128)  # password
    

#     created_at = models.DateTimeField(auto_now_add=True)  # timestamp

#     def __str__(self):
#         return self.name
   

# class Registration(models.Model):
#     # Owner relationship
#     owner = models.ForeignKey(OwnerRegistration, on_delete=models.CASCADE, related_name='registrations')
    
#     # Step 1: Stay Type
#     stay_type = models.CharField(max_length=20, choices=STAY_TYPE_CHOICES)
    
#     # Step 2: Stay Details - Hostel specific
#     hostel_name = models.CharField(max_length=255, blank=True, null=True)
#     hostel_type = models.CharField(max_length=20, choices=HOSTEL_TYPE_CHOICES, blank=True, null=True)
#     wifi = models.BooleanField(default=False)
#     parking = models.BooleanField(default=False)
#     lift = models.BooleanField(default=False)

#     # Step 2: Stay Details - Apartment specific
#     apartment_name = models.CharField(max_length=255, blank=True, null=True)
#     bhk = models.CharField(max_length=10, blank=True, null=True)
#     tenant_type = models.CharField(max_length=50, choices=TENANT_TYPE_CHOICES, blank=True, null=True)
#     flat_area = models.CharField(max_length=20, blank=True, null=True)  # in sqft
#     bedrooms = models.IntegerField(blank=True, null=True)
#     bathrooms = models.IntegerField(blank=True, null=True)
#     rent = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
#     car_parking = models.CharField(max_length=50, blank=True, null=True)
#     negotiable = models.BooleanField(default=False)
#     cost = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)

#     # Step 2: Stay Details - Commercial specific
#     commercial_name = models.CharField(max_length=255, blank=True, null=True)
#     usage = models.CharField(max_length=20, choices=USAGE_CHOICES, blank=True, null=True)

#     # Common fields
#     location = models.CharField(max_length=500)
#     facilities = models.TextField(default='[]', blank=True)  # JSON array of selected + custom facilities

#     # Bank details
#     bank_name = models.CharField(max_length=255)
#     ifsc = models.CharField(max_length=11)
#     account_no = models.CharField(max_length=18)

#     # Floors data (JSON format for storing multiple floors with rooms)
#     floors_data = models.TextField(default='[]', blank=True)  # JSON array of floor data

#     # Documents
#     property_document = models.FileField(upload_to='documents/', blank=True, null=True)
#     identity_proof = models.FileField(upload_to='documents/', blank=True, null=True)
#     home_pics = models.ManyToManyField('HomePic', blank=True)

#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)

#     def __str__(self):
#         return f"{self.owner.name} - {self.get_stay_type_display()}"

#     class Meta:
#         ordering = ['-created_at']

# class HomePic(models.Model):
#     file = models.FileField(upload_to='home_pics/')
#     # Added more fields for better management
#     caption = models.CharField(max_length=255, blank=True, null=True)
#     uploaded_at = models.DateTimeField(auto_now_add=True)

#     def __str__(self):
#         return f"Home Picture - {self.uploaded_at.strftime('%Y-%m-%d')}"

#     class Meta:
#         ordering = ['-uploaded_at']


# class Floor(models.Model):
#     """Floors for hostels and apartments"""
#     registration = models.ForeignKey(Registration, on_delete=models.CASCADE, related_name='floors')
#     floor_no = models.IntegerField()
#     created_at = models.DateTimeField(auto_now_add=True)

#     class Meta:
#         ordering = ['floor_no']

#     def __str__(self):
#         return f"Floor {self.floor_no} - {self.registration.owner.name}"


# class Room(models.Model):
#     """Rooms for hostels - stores room details like beds/sharing"""
#     floor = models.ForeignKey(Floor, on_delete=models.CASCADE, related_name='rooms')
#     room_no = models.IntegerField()
#     beds = models.IntegerField(default=1)  # Number of beds/people sharing
#     created_at = models.DateTimeField(auto_now_add=True)

#     class Meta:
#         ordering = ['room_no']

#     def __str__(self):
#         return f"Room {self.room_no} - {self.beds} bed(s)"


# class Flat(models.Model):
#     """Apartments/Flats for apartment properties"""
#     floor = models.ForeignKey(Floor, on_delete=models.CASCADE, related_name='flats')
#     flat_no = models.IntegerField()
#     bhk = models.CharField(max_length=10)  # 1BHK, 2BHK, 3BHK, etc.
#     created_at = models.DateTimeField(auto_now_add=True)

#     class Meta:
#         ordering = ['flat_no']

#     def __str__(self):
#         return f"Flat {self.flat_no} ({self.bhk}) - {self.floor.registration.owner.name}"


# class CommercialSpace(models.Model):
#     """Commercial spaces for commercial properties"""
#     floor = models.ForeignKey(Floor, on_delete=models.CASCADE, related_name='commercial_spaces')
#     area = models.DecimalField(max_digits=10, decimal_places=2)  # Area in sqft
#     usage_type = models.CharField(max_length=50, blank=True, null=True)  # Retail, Office, etc.
#     created_at = models.DateTimeField(auto_now_add=True)

#     class Meta:
#         ordering = ['-created_at']

#     def __str__(self):
#         return f"Commercial Space - {self.area} sqft - {self.floor.registration.owner.name}"


from django.db import models


# ===============================
# DEFAULT FACILITY LISTS
# ===============================
def default_facilities():
    """Return default facilities list. Wrapped in callable to avoid mutable default."""
    return ["wifi", "mess", "laundry", "security", "parking"]


# ===============================
# STEP 1 — OWNER TABLE
# ===============================
class OwnerRegistration(models.Model):
    name = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15)
    password = models.CharField(max_length=128)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


# ===============================
# COMMON PROPERTY TABLE
# (created in step 2 first)
# ===============================
STAY_TYPE_CHOICES = [
    ('hostel', 'Hostel'),
    ('apartment', 'Apartment'),
    ('commercial', 'Commercial'),
]


class Property(models.Model):
    owner = models.ForeignKey(OwnerRegistration, on_delete=models.CASCADE)
    stay_type = models.CharField(max_length=20, choices=STAY_TYPE_CHOICES)
    location = models.CharField(max_length=300)

    # optional total number of floors for the property
    floors = models.IntegerField(blank=True, null=True)

    bank_name = models.CharField(max_length=200)
    ifsc = models.CharField(max_length=20)
    account_no = models.CharField(max_length=25)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.owner.name} - {self.stay_type}"


# ===============================
# HOSTEL TABLE
# ===============================
HOSTEL_TYPE_CHOICES = [
    ('boys', 'Boys'),
    ('girls', 'Girls'),
    ('coliving', 'Co-Living'),
]


class HostelDetails(models.Model):
    property = models.OneToOneField(Property, on_delete=models.CASCADE)

    hostel_name = models.CharField(max_length=255)
    hostel_type = models.CharField(max_length=20, choices=HOSTEL_TYPE_CHOICES)

    # remove wifi/parking/facilities per request and add room-level fields
    lift = models.BooleanField(default=False)

    # number of rooms in the hostel (optional)
    rooms = models.IntegerField(blank=True, null=True)
    # total beds (optional) - useful when hostel manages beds centrally
    beds = models.IntegerField(blank=True, null=True)
    # sharing: number of people sharing per room (optional)
    sharing = models.IntegerField(blank=True, null=True)


    def __str__(self):
        return self.hostel_name


# ===============================
# APARTMENT TABLE
# ===============================
TENANT_TYPE_CHOICES = [
    ('bachelors', 'Bachelors'),
    ('family', 'Family'),
    ('students', 'Students'),
]


class ApartmentDetails(models.Model):
    property = models.OneToOneField(Property, on_delete=models.CASCADE)

    apartment_name = models.CharField(max_length=255)
    bhk = models.CharField(max_length=10)
    tenant_type = models.CharField(max_length=20, choices=TENANT_TYPE_CHOICES)

    # bathrooms field removed per user request
    # rent field removed per user request
    # store as real JSON array so new items can be appended easily
    facilities = models.JSONField(default=default_facilities, blank=True)
    
    # Apartment-specific fields
    flat_number = models.IntegerField(blank=True, null=True)  # Which flat number
    flat_count = models.IntegerField(blank=True, null=True)   # Total flats in the property

    def __str__(self):
        return self.apartment_name


# ===============================
# COMMERCIAL TABLE
# ===============================
# `usage` was originally intended to describe the type of commercial space
# (retail/office/warehouse) but clients are also sending values like "Lease"
# or "Rent" to indicate the transaction type.  Keep the original choices for
# backwards compatibility and add the new ones.  The serializer will
# lowercase/normalize incoming values so the model always stores a lowercase
# string.
USAGE_CHOICES = [
    ('retail', 'Retail'),
    ('office', 'Office'),
    ('warehouse', 'Warehouse'),
    ('lease', 'Lease'),    # new option added for frontend
    ('rent', 'Rent'),      # new option added for frontend
]


class CommercialDetails(models.Model):
    property = models.OneToOneField(Property, on_delete=models.CASCADE)

    property_name = models.CharField(max_length=255)
    usage = models.CharField(max_length=50, choices=USAGE_CHOICES)
    # area is not required for lease/rent transaction-type entries; make it
    # nullable so `CommercialDetails` creation doesn't crash when it's missing.
    area = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    # store as real JSON array so new items can be appended easily
    facilities = models.JSONField(default=default_facilities, blank=True)
    # Commercial-specific: floor-level area breakdown (JSON: [{floor_no: 1, area: 500}, ...])
    floors_data = models.JSONField(default=list, blank=True)
    

    def __str__(self):
        return self.property_name


# ===============================
# DOCUMENTS + IMAGES TABLE
# (identity proof + property docs + hostel/apartment pics)
# ===============================
class PropertyMedia(models.Model):
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='media')

    identity_proof = models.FileField(upload_to='identity/', blank=True, null=True)
    property_document = models.FileField(upload_to='documents/', blank=True, null=True)

    image = models.ImageField(upload_to='property_images/', blank=True, null=True)

    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Media - {self.property.id}"

