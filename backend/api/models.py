from django.db import models


# =================================
# DEFAULT FACILITIES
# =================================
def default_facilities():
    return [
        "wifi", "parking", "food", "power_backup", "security",
        "play_area", "mess", "laundry", "water", "gym", "ac", "non_ac"
    ]


# =================================
# OWNER
# =================================
class OwnerRegistration(models.Model):
    name = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15)
    password = models.CharField(max_length=128)

    # Accept any uploaded identity document (image or document)
    identity_proof = models.FileField(upload_to='OwnerImages/', blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


# =================================
# PROPERTY
# =================================
STAY_TYPE_CHOICES = [
    ('hostel', 'Hostel'),
    ('apartment', 'Apartment'),
    ('commercial', 'Commercial'),
]


class Property(models.Model):
    owner = models.ForeignKey(OwnerRegistration, on_delete=models.CASCADE)
    stay_type = models.CharField(max_length=20, choices=STAY_TYPE_CHOICES)
    location = models.CharField(max_length=300)

    floors = models.IntegerField(default=0)

    bank_name = models.CharField(max_length=200)
    ifsc = models.CharField(max_length=20)
    account_no = models.CharField(max_length=25)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.owner.name} - {self.stay_type}"


# =================================
# HOSTEL
# =================================
HOSTEL_TYPE_CHOICES = [
    ('boys', 'Boys'),
    ('girls', 'Girls'),
    ('coliving', 'Co-Living'),
]


class HostelDetails(models.Model):
    property = models.OneToOneField(Property, on_delete=models.CASCADE)

    hostel_name = models.CharField(max_length=255)
    hostel_type = models.CharField(max_length=20, choices=HOSTEL_TYPE_CHOICES)

    # ✅ FIX: avoid null
    rooms = models.IntegerField(default=0)
    beds = models.IntegerField(default=0)
    sharing = models.IntegerField(default=0)

    facilities = models.JSONField(default=list, blank=True)

    property_document = models.FileField(upload_to='documents/', blank=True, null=True)

    def __str__(self):
        return self.hostel_name


# =================================
# APARTMENT
# =================================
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

    flat_number = models.IntegerField(default=0)
    flat_count = models.IntegerField(default=0)

    facilities = models.JSONField(default=list, blank=True)

    property_document = models.FileField(upload_to='documents/', blank=True, null=True)

    def __str__(self):
        return self.apartment_name


# =================================
# COMMERCIAL
# =================================
USAGE_CHOICES = [
    ('retail', 'Retail'),
    ('office', 'Office'),
    ('warehouse', 'Warehouse'),
    ('lease', 'Lease'),
    ('rent', 'Rent'),
]


class CommercialDetails(models.Model):
    property = models.OneToOneField(Property, on_delete=models.CASCADE)

    property_name = models.CharField(max_length=255)
    usage = models.CharField(max_length=50, choices=USAGE_CHOICES)

    area = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)

    facilities = models.JSONField(default=list, blank=True)
    floors_data = models.JSONField(default=list, blank=True)

    property_document = models.FileField(upload_to='documents/', blank=True, null=True)

    def __str__(self):
        return self.property_name


# =================================
# ✅ NEW — MULTIPLE IMAGES SUPPORT
# =================================
class PropertyImage(models.Model):
    property = models.ForeignKey(
        Property,
        on_delete=models.CASCADE,
        related_name="images"
    )

    image = models.ImageField(upload_to='property_images/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Image for {self.property.id}"