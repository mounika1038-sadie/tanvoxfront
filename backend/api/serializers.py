from rest_framework import serializers
from django.db import transaction

from .models import (
    OwnerRegistration,
    Property,
    HostelDetails,
    ApartmentDetails,
    CommercialDetails,
    PropertyMedia,
    default_facilities,
)


# custom integer field that tolerates list input by counting elements
class FloorsField(serializers.IntegerField):
    def to_internal_value(self, data):
        if isinstance(data, list):
            # convert list-of-anything to its length
            data = len(data)
        return super().to_internal_value(data)


# ===============================
# OWNER SERIALIZER
# ===============================
class OwnerRegistrationSerializer(serializers.ModelSerializer):
    class Meta:
        model = OwnerRegistration
        fields = ['id', 'name', 'email', 'phone', 'created_at']
        read_only_fields = ['id', 'created_at']


# ===============================
# HOSTEL DETAILS SERIALIZER
# ===============================
class HostelDetailsSerializer(serializers.ModelSerializer):
    class Meta:
        model = HostelDetails
        fields = ['id', 'property', 'hostel_name', 'hostel_type', 'lift', 'rooms', 'beds', 'sharing']
        read_only_fields = ['id']

    def to_representation(self, instance):
        """Omit fields that are unset (None or empty string) from API responses."""
        rep = super().to_representation(instance)
        return {k: v for k, v in rep.items() if v is not None and v != ''}


# ===============================
# APARTMENT DETAILS SERIALIZER
# ===============================
class ApartmentDetailsSerializer(serializers.ModelSerializer):
    class Meta:
        model = ApartmentDetails
        fields = ['id', 'property', 'apartment_name', 'bhk', 'tenant_type', 'facilities', 'flat_number', 'flat_count']
        read_only_fields = ['id']

    def to_representation(self, instance):
        rep = super().to_representation(instance)
        return {k: v for k, v in rep.items() if v is not None and v != ''}


# ===============================
# COMMERCIAL DETAILS SERIALIZER
# ===============================
class CommercialDetailsSerializer(serializers.ModelSerializer):
    class Meta:
        model = CommercialDetails
        fields = ['id', 'property', 'property_name', 'usage', 'area', 'facilities', 'floors_data']
        read_only_fields = ['id']

    def to_representation(self, instance):
        rep = super().to_representation(instance)
        return {k: v for k, v in rep.items() if v is not None and v != ''}


# ===============================
# PROPERTY MEDIA SERIALIZER
# ===============================
class PropertyMediaSerializer(serializers.ModelSerializer):
    class Meta:
        model = PropertyMedia
        fields = ['id', 'property', 'identity_proof', 'property_document', 'image', 'uploaded_at']
        read_only_fields = ['id', 'uploaded_at']


# ===============================
# PROPERTY SERIALIZER (WITH NESTED DATA)
# ===============================
class PropertySerializer(serializers.ModelSerializer):
    owner = OwnerRegistrationSerializer(read_only=True)
    owner_id = serializers.PrimaryKeyRelatedField(
        queryset=OwnerRegistration.objects.all(),
        source='owner',
        write_only=True
    )
    
    # explicit source needed because the reverse one-to-one attributes
    # use the model class name without underscore (e.g. `commercialdetails`).
    hostel_details = HostelDetailsSerializer(source='hosteldetails', read_only=True)
    apartment_details = ApartmentDetailsSerializer(source='apartmentdetails', read_only=True)
    commercial_details = CommercialDetailsSerializer(source='commercialdetails', read_only=True)
    media = PropertyMediaSerializer(many=True, read_only=True)
    
    class Meta:
        model = Property
        fields = [
            'id', 
            'owner', 
            'owner_id',
            'stay_type', 
            'location', 
            'floors',
            'bank_name', 
            'ifsc', 
            'account_no',
            'created_at',
            'hostel_details',
            'apartment_details',
            'commercial_details',
            'media'
        ]
        read_only_fields = ['id', 'created_at']


# ===============================
# FLOOR DATA SERIALIZER
# (For nested floor structure with rooms)
# ===============================
class FloorDataSerializer(serializers.Serializer):
    """Nested serializer for floor data with rooms."""
    floor_no = serializers.IntegerField(required=False, allow_null=True)
    rooms = serializers.ListField(required=False, default=list)


# ===============================
# COMPLETE REGISTRATION SERIALIZER
# (For creating property with all details in one request)
# ===============================
class CompleteRegistrationSerializer(serializers.Serializer):
    # Owner details
    owner_name = serializers.CharField(max_length=150)
    owner_email = serializers.EmailField()
    owner_phone = serializers.CharField(max_length=15)
    owner_password = serializers.CharField(max_length=128, write_only=True)

    # Property details
    stay_type = serializers.ChoiceField(choices=['hostel', 'apartment', 'commercial'])
    location = serializers.CharField(max_length=300)
    # allow floors to be an integer or a list (converted to count)
    floors = FloorsField(required=False, allow_null=True)
    # allow client to supply a list of facility names (combined with defaults later)
    facilities = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    bank_name = serializers.CharField(max_length=200)
    ifsc = serializers.CharField(max_length=20)
    account_no = serializers.CharField(max_length=25)

    # Hostel specific
    hostel_name = serializers.CharField(max_length=255, required=False, allow_blank=True)
    hostel_type = serializers.ChoiceField(choices=['boys', 'girls', 'coed', 'coliving'], required=False)
    lift = serializers.BooleanField(default=False, required=False)
    rooms = serializers.IntegerField(required=False, allow_null=True)
    beds = serializers.IntegerField(required=False, allow_null=True)
    sharing = serializers.IntegerField(required=False, allow_null=True)

    # Apartment specific
    apartment_name = serializers.CharField(max_length=255, required=False, allow_blank=True)
    bhk = serializers.CharField(max_length=10, required=False, allow_blank=True)
    tenant_type = serializers.ChoiceField(choices=['bachelors', 'family', 'students'], required=False)
    # bathrooms and rent removed for apartment
    flat_number = serializers.IntegerField(required=False, allow_null=True)  # Which flat number
    flat_count = serializers.IntegerField(required=False, allow_null=True)    # Total flats

    # Commercial specific
    property_name = serializers.CharField(max_length=255, required=False, allow_blank=True)
    # Note: clients historically sent values like 'Lease' or 'rent', which
    # do not match the original "commercial use" choices.  We'll accept both
    # the old options and the new transaction types and normalize to lowercase
    # so the database always stores a consistent string.
    _USAGE_CHOICES = ['retail', 'office', 'warehouse', 'lease', 'rent']
    usage = serializers.ChoiceField(choices=_USAGE_CHOICES, required=False)
    area = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)
    floors_data = serializers.ListField(required=False, default=list)  # [{floor_no, area}, ...]


    # Images
    images = serializers.ListField(
        child=serializers.FileField(),
        required=False,
        default=list
    )

    # Documents
    identity_proof = serializers.FileField(required=False, allow_null=True)
    property_document = serializers.FileField(required=False, allow_null=True)


    # ✅ MUST BE INSIDE CLASS
    @transaction.atomic
    def create(self, validated_data):

        # ================= OWNER =================
        owner = OwnerRegistration.objects.create(
            name=validated_data.get('owner_name'),
            email=validated_data.get('owner_email'),
            phone=validated_data.get('owner_phone'),
            password=validated_data.get('owner_password')
        )

        # ================= PROPERTY =================
        prop_kwargs = {
            'owner': owner,
            'stay_type': validated_data.get('stay_type'),
            'location': validated_data.get('location'),
            'bank_name': validated_data.get('bank_name'),
            'ifsc': validated_data.get('ifsc'),
            'account_no': validated_data.get('account_no'),
        }
        if 'floors' in validated_data and validated_data.get('floors') is not None:
            prop_kwargs['floors'] = validated_data.get('floors')
        prop = Property.objects.create(**prop_kwargs)

        stay_type = validated_data.get('stay_type')

        # ================= HOSTEL =================
        if stay_type == 'hostel':
            # Build kwargs only for values actually provided so we don't
            # overwrite existing defaults with explicit NULLs or empty strings.
            hostel_kwargs = {'property': prop}
            if 'hostel_name' in validated_data and validated_data.get('hostel_name') != '':
                hostel_kwargs['hostel_name'] = validated_data.get('hostel_name')
            if 'hostel_type' in validated_data and validated_data.get('hostel_type') is not None:
                hostel_kwargs['hostel_type'] = validated_data.get('hostel_type')
            # lift is boolean, default False when omitted
            hostel_kwargs['lift'] = validated_data.get('lift', False)
            if 'rooms' in validated_data and validated_data.get('rooms') is not None:
                hostel_kwargs['rooms'] = validated_data.get('rooms')
            if 'beds' in validated_data and validated_data.get('beds') is not None:
                hostel_kwargs['beds'] = validated_data.get('beds')
            if 'sharing' in validated_data and validated_data.get('sharing') is not None:
                hostel_kwargs['sharing'] = validated_data.get('sharing')

            HostelDetails.objects.create(**hostel_kwargs)

        # ================= APARTMENT =================
        elif stay_type == 'apartment':
            # Build kwargs only for provided values to avoid writing NULLs.
            apartment_kwargs = {'property': prop}
            if 'apartment_name' in validated_data and validated_data.get('apartment_name') != '':
                apartment_kwargs['apartment_name'] = validated_data.get('apartment_name')
            if 'bhk' in validated_data and validated_data.get('bhk') is not None:
                apartment_kwargs['bhk'] = validated_data.get('bhk')
            if 'tenant_type' in validated_data and validated_data.get('tenant_type') is not None:
                apartment_kwargs['tenant_type'] = validated_data.get('tenant_type')
            # Only set facilities if the client explicitly sent them; otherwise
            # allow model default to apply.
            if 'facilities' in validated_data:
                submitted = validated_data.get('facilities') or []
                apartment_kwargs['facilities'] = list(dict.fromkeys(default_facilities() + submitted))
            if 'flat_number' in validated_data and validated_data.get('flat_number') is not None:
                apartment_kwargs['flat_number'] = validated_data.get('flat_number')
            if 'flat_count' in validated_data and validated_data.get('flat_count') is not None:
                apartment_kwargs['flat_count'] = validated_data.get('flat_count')

            ApartmentDetails.objects.create(**apartment_kwargs)

        # ================= COMMERCIAL =================
        elif stay_type == 'commercial':
            commercial_kwargs = {'property': prop}
            if 'property_name' in validated_data and validated_data.get('property_name') != '':
                commercial_kwargs['property_name'] = validated_data.get('property_name')
            if 'usage' in validated_data and validated_data.get('usage') is not None:
                commercial_kwargs['usage'] = validated_data.get('usage')
            # only include area if explicitly provided
            if 'area' in validated_data and validated_data.get('area') is not None:
                commercial_kwargs['area'] = validated_data.get('area')
            # Only set facilities if client sent them.
            if 'facilities' in validated_data:
                submitted = validated_data.get('facilities') or []
                commercial_kwargs['facilities'] = list(dict.fromkeys(default_facilities() + submitted))
            # Only include floors_data if client provided it
            if 'floors_data' in validated_data and validated_data.get('floors_data'):
                commercial_kwargs['floors_data'] = validated_data.get('floors_data')

            CommercialDetails.objects.create(**commercial_kwargs)

        # ================= IMAGES =================
        for img in validated_data.get('images', []):
            PropertyMedia.objects.create(property=prop, image=img)

        # ================= DOCUMENTS =================
        identity = validated_data.get('identity_proof')
        if identity:
            PropertyMedia.objects.create(property=prop, identity_proof=identity)

        prop_doc = validated_data.get('property_document')
        if prop_doc:
            PropertyMedia.objects.create(property=prop, property_document=prop_doc)

        return prop

    # enforce normalization prior to field validation (usage lowercase, floors list->int)
    def to_internal_value(self, data):
        # data may already have been coerced to dict by the parser
        if isinstance(data, dict):
            # normalize usage field
            if 'usage' in data and isinstance(data['usage'], str):
                data = data.copy()
                data['usage'] = data['usage'].lower()
            # convert floors list to its length
            if 'floors' in data and isinstance(data['floors'], list):
                data = data.copy()
                data['floors'] = len(data['floors'])
        return super().to_internal_value(data)

    # additional validator still present for future normalization
    def validate_usage(self, value):
        return value.lower()