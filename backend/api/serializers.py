from rest_framework import serializers
from django.db import transaction

from .models import (
    OwnerRegistration,
    Property,
    HostelDetails,
    ApartmentDetails,
    CommercialDetails,
    PropertyImage
)


# ==========================================
# IMAGE SERIALIZER
# ==========================================
class PropertyImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = PropertyImage
        fields = ['id', 'image']


# ==========================================
# OWNER
# ==========================================
class OwnerRegistrationSerializer(serializers.ModelSerializer):
    class Meta:
        model = OwnerRegistration
        fields = ['id', 'name', 'email', 'phone', 'identity_proof', 'created_at']
        read_only_fields = ['id', 'created_at']


# ==========================================
# HOSTEL
# ==========================================
class HostelDetailsSerializer(serializers.ModelSerializer):
    class Meta:
        model = HostelDetails
        fields = '__all__'


# ==========================================
# APARTMENT
# ==========================================
class ApartmentDetailsSerializer(serializers.ModelSerializer):
    class Meta:
        model = ApartmentDetails
        fields = '__all__'


# ==========================================
# COMMERCIAL
# ==========================================
class CommercialDetailsSerializer(serializers.ModelSerializer):
    class Meta:
        model = CommercialDetails
        fields = '__all__'


# ==========================================
# PROPERTY (WITH NESTED + IMAGES)
# ==========================================
class PropertySerializer(serializers.ModelSerializer):
    owner = OwnerRegistrationSerializer(read_only=True)

    hostel_details = HostelDetailsSerializer(source='hosteldetails', read_only=True)
    apartment_details = ApartmentDetailsSerializer(source='apartmentdetails', read_only=True)
    commercial_details = CommercialDetailsSerializer(source='commercialdetails', read_only=True)

    images = PropertyImageSerializer(many=True, read_only=True)

    class Meta:
        model = Property
        fields = '__all__'


# ==========================================
# COMPLETE REGISTRATION (CREATE EVERYTHING)
# ==========================================
class CompleteRegistrationSerializer(serializers.Serializer):

    # ===== OWNER =====
    owner_name = serializers.CharField()
    owner_email = serializers.EmailField()
    owner_phone = serializers.CharField()
    owner_password = serializers.CharField(write_only=True)
    identity_proof = serializers.FileField(required=False)

    # ===== PROPERTY =====
    stay_type = serializers.ChoiceField(choices=['hostel', 'apartment', 'commercial'])
    location = serializers.CharField()

    # custom field to accept either integer or list-of-dicts
    class FloorsField(serializers.IntegerField):
        def to_internal_value(self, data):
            if isinstance(data, list):
                return len(data)
            return super().to_internal_value(data)

    floors = FloorsField(required=False)

    bank_name = serializers.CharField()
    ifsc = serializers.CharField()
    account_no = serializers.CharField()

    facilities = serializers.ListField(
        child=serializers.CharField(),
        required=False,
        default=list
    )

    # ===== HOSTEL =====
    hostel_name = serializers.CharField(required=False)
    hostel_type = serializers.CharField(required=False)
    rooms = serializers.IntegerField(required=False)
    beds = serializers.IntegerField(required=False)
    sharing = serializers.IntegerField(required=False)

    # ===== APARTMENT =====
    apartment_name = serializers.CharField(required=False)
    bhk = serializers.CharField(required=False)
    tenant_type = serializers.CharField(required=False)
    flat_number = serializers.IntegerField(required=False)
    flat_count = serializers.IntegerField(required=False)

    # ===== COMMERCIAL =====
    property_name = serializers.CharField(required=False)
    usage = serializers.CharField(required=False)
    area = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)
    floors_data = serializers.ListField(required=False)

    # ===== FILES =====
    images = serializers.ListField(
        child=serializers.FileField(),
        required=False
    )
    property_document = serializers.FileField(required=False)

    # ===== VALIDATION HELPERS =====
    def validate_usage(self, value):
        # accept case-insensitive input
        if value is None:
            return value
        return value.lower()

    def validate_floors(self, value):
        # client may send a list of floor dicts; we only care about count
        if isinstance(value, list):
            return len(value)
        return value

    # ==========================================
    # CREATE EVERYTHING
    # ==========================================
    @transaction.atomic
    def create(self, validated_data):

        images = validated_data.pop('images', [])
        facilities = validated_data.pop('facilities', [])

        # OWNER
        owner = OwnerRegistration.objects.create(
            name=validated_data.pop('owner_name'),
            email=validated_data.pop('owner_email'),
            phone=validated_data.pop('owner_phone'),
            password=validated_data.pop('owner_password'),
            identity_proof=validated_data.pop('identity_proof', None)
        )

        # PROPERTY
        prop = Property.objects.create(
            owner=owner,
            stay_type=validated_data['stay_type'],
            location=validated_data['location'],
            floors=validated_data.get('floors', 0),
            bank_name=validated_data['bank_name'],
            ifsc=validated_data['ifsc'],
            account_no=validated_data['account_no'],
        )

        stay = validated_data['stay_type']

        if stay == 'hostel':
            HostelDetails.objects.create(
                property=prop,
                hostel_name=validated_data.get('hostel_name'),
                hostel_type=validated_data.get('hostel_type'),
                rooms=validated_data.get('rooms', 0),
                beds=validated_data.get('beds', 0),
                sharing=validated_data.get('sharing', 0),
                facilities=facilities,
                property_document=validated_data.get('property_document')
            )

        elif stay == 'apartment':
            ApartmentDetails.objects.create(
                property=prop,
                apartment_name=validated_data.get('apartment_name'),
                bhk=validated_data.get('bhk'),
                tenant_type=validated_data.get('tenant_type'),
                flat_number=validated_data.get('flat_number', 0),
                flat_count=validated_data.get('flat_count', 0),
                facilities=facilities,
                property_document=validated_data.get('property_document')
            )

        elif stay == 'commercial':
            CommercialDetails.objects.create(
                property=prop,
                property_name=validated_data.get('property_name'),
                usage=validated_data.get('usage'),
                area=validated_data.get('area'),
                floors_data=validated_data.get('floors_data', []),
                facilities=facilities,
                property_document=validated_data.get('property_document')
            )

        for img in images:
            PropertyImage.objects.create(property=prop, image=img)

        return prop