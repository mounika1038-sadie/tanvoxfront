import json
from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.views.decorators.csrf import ensure_csrf_cookie

from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.response import Response
from rest_framework import status
from rest_framework.exceptions import ParseError

from .models import Property
from .serializers import (
    CompleteRegistrationSerializer,
    PropertySerializer
)


# ======================================
# SAVE + FETCH PROPERTY
# ======================================
@api_view(['GET', 'POST'])
@parser_classes([MultiPartParser, FormParser, JSONParser])
def echo(request):

    # ======================================
    # POST → SAVE
    # ======================================
    if request.method == 'POST':

        # Debug: log incoming content-type for multipart parsing issues
        ct = request.META.get('CONTENT_TYPE') or request.content_type
        print(f"DEBUG: Incoming CONTENT_TYPE -> {ct}")

        try:
            data = request.data.copy()
        except ParseError as pe:
            # provide helpful debug info when multipart parsing fails
            body_preview = None
            try:
                body_preview = request.body[:1000]
            except Exception:
                body_preview = b'<unavailable>'
            print("❌ Multipart parse error:", str(pe))
            print(f"DEBUG: CONTENT_TYPE={ct}")
            print(f"DEBUG: Request META keys: {list(request.META.keys())[:30]}")
            print(f"DEBUG: Body preview (first 1000 bytes): {body_preview}")
            # Try to recover: if the body looks like JSON, parse it as JSON fallback
            try:
                if isinstance(body_preview, (bytes, bytearray)) and body_preview.strip().startswith(b'{'):
                    parsed = json.loads(request.body.decode('utf-8'))
                    print('⚠️ Fallback: parsed raw body as JSON after multipart parse error')
                    data = parsed
                else:
                    return Response({
                        'detail': 'Multipart parse error - check Content-Type header and multipart boundary',
                        'content_type': ct,
                    }, status=status.HTTP_400_BAD_REQUEST)
            except Exception as e:
                print('❌ Fallback JSON parse failed:', e)
                return Response({
                    'detail': 'Multipart parse error - check Content-Type header and multipart boundary',
                    'content_type': ct,
                }, status=status.HTTP_400_BAD_REQUEST)

        # normalize boolean facility flags globally (top-level or nested later)
        if isinstance(data, dict):
            fac_flags = []
            for flag in ('wifi', 'parking', 'lift'):
                if flag in data and data.get(flag):
                    fac_flags.append(flag)
                    data.pop(flag, None)
            if fac_flags:
                # append to existing facilities array if present
                if 'facilities' in data and isinstance(data.get('facilities'), list):
                    data['facilities'] = data.get('facilities') + fac_flags
                else:
                    data['facilities'] = fac_flags

        # If client sent nested JSON with keys 'owner', 'property', 'details',
        # normalize to the flat shape our serializer expects.
        if isinstance(data, dict) and any(k in data for k in ('owner', 'property', 'details', 'hostel_details', 'apartment_details', 'commercial_details')):
            normalized = {}
            owner = data.get('owner', {}) or {}
            normalized['owner_name'] = owner.get('name') or owner.get('owner_name')
            normalized['owner_email'] = owner.get('email') or owner.get('owner_email')
            normalized['owner_phone'] = owner.get('phone') or owner.get('owner_phone')
            normalized['owner_password'] = owner.get('password') or owner.get('owner_password')

            prop = data.get('property', {}) or {}
            normalized['stay_type'] = prop.get('stay_type') or prop.get('stayType') or data.get('stay_type')
            normalized['location'] = prop.get('location') or prop.get('address') or data.get('location')
            normalized['bank_name'] = prop.get('bank_name') or prop.get('bankName')
            normalized['ifsc'] = prop.get('ifsc')
            normalized['account_no'] = prop.get('account_no') or prop.get('accountNo')
            # total floors may appear under property object or at top level
            if 'floors' in prop:
                normalized['floors'] = prop.get('floors')
            elif 'floors' in data:
                normalized['floors'] = data.get('floors')

            # facilities sometimes appear at top level instead of details
            if 'facilities' in data:
                normalized['facilities'] = data.get('facilities')

            # details may be under various keys depending on client
            details = data.get('details') or data.get('hostel_details') or data.get('apartment_details') or data.get('commercial_details') or {}
            # copy possible detail keys (apartment/commercial/hostel)
            for key in ['apartment_name','bhk','tenant_type','flat_number','flat_count','facilities','property_name','usage','area','hostel_name','hostel_type','wifi','parking','lift','floors','floors_data']:
                if key in details:
                    normalized[key] = details.get(key)

            # also bring wifi/parking/lift flags from top level if present
            for flag in ('wifi','parking','lift'):
                if flag in data and flag not in normalized:
                    normalized[flag] = data.get(flag)

            # convert boolean facility flags (wifi/parking/lift) into a list
            flags = []
            for flag in ('wifi', 'parking', 'lift'):
                if normalized.get(flag):
                    flags.append(flag)
                # remove flag afterwards to avoid confusing serializer
                normalized.pop(flag, None)
            if flags:
                # merge with any existing facilities list
                existing = normalized.get('facilities') or []
                normalized['facilities'] = existing + flags

            # preserve uploaded files lists if present
            if isinstance(data.get('images'), list) and data.get('images'):
                normalized['images'] = data.get('images')
            if data.get('identity_proof'):
                normalized['identity_proof'] = data.get('identity_proof')
            if data.get('property_document'):
                normalized['property_document'] = data.get('property_document')

            data = normalized

        # Parse JSON fields if sent as string
        for key in ['floors', 'facilities', 'floors_data']:
            if key in data and isinstance(data[key], str):
                try:
                    data[key] = json.loads(data[key])
                except json.JSONDecodeError:
                    pass

        # Log the parsed floors value for debugging (could be int or list)
        if 'floors' in data:
            print(f"DEBUG: floors type = {type(data['floors'])}")
            print(f"DEBUG: floors value = {data['floors']}")
            # accept an array-of-dicts from the frontend and convert to count
            if isinstance(data['floors'], list):
                # log first element for insight
                if len(data['floors']) > 0:
                    print(f"DEBUG: floors[0] type = {type(data['floors'][0])}")
                    print(f"DEBUG: floors[0] value = {data['floors'][0]}")
                # replace list with its length so serializer/integer field is happy
                data['floors'] = len(data['floors'])
                print(f"DEBUG: normalized floors to integer {data['floors']}")

        # Attach images
        if request.FILES:
            # Normalize common file field names from the client to our serializer keys
            # images may be sent as 'images', 'homePics', 'home_pics', etc.
            image_keys = ['images', 'homePics', 'home_pics', 'homePictures']
            collected_images = []
            for k in image_keys:
                if k in request.FILES:
                    # getlist works when multiple files sent with same key
                    try:
                        collected_images.extend(request.FILES.getlist(k))
                    except Exception:
                        collected_images.append(request.FILES.get(k))

            # also accept 'image' singular
            if 'image' in request.FILES and not collected_images:
                collected_images.append(request.FILES.get('image'))

            if collected_images:
                data.setlist('images', collected_images)

            # Map identity document common keys -> identity_proof
            identity_keys = ['identity_proof', 'identityProof', 'identity', 'identity_proof_file']
            for k in identity_keys:
                if k in request.FILES:
                    data['identity_proof'] = request.FILES.get(k)
                    break

            # Map property document common keys -> property_document
            propdoc_keys = ['property_document', 'property', 'propertyDoc', 'property_document_file', 'propertyDocument']
            for k in propdoc_keys:
                if k in request.FILES:
                    data['property_document'] = request.FILES.get(k)
                    break

            # DEBUG: show which files we ended up mapping
            if request.FILES:
                print(f"DEBUG: files received -> {list(request.FILES.keys())}")
                # log sizes/names for extra visibility
                for key, f in request.FILES.items():
                    try:
                        print(f"DEBUG: file {key}: name={f.name}, size={getattr(f, 'size', 'unknown')}")
                    except Exception:
                        pass

        serializer = CompleteRegistrationSerializer(data=data)

        if serializer.is_valid():
            try:
                prop = serializer.save()
            except Exception as e:
                # catch common integrity errors (duplicate email, FK violations, etc.)
                from django.db import IntegrityError
                if isinstance(e, IntegrityError):
                    print("❌ Database integrity error during save:", e)
                    return Response({
                        "detail": str(e),
                    }, status=status.HTTP_400_BAD_REQUEST)
                # re-raise unexpected exceptions so they surface in debug
                raise
            print(f"✅ Saved successfully: property_id={prop.id}")
            # return the newly created object so clients can inspect fields
            response_data = PropertySerializer(prop).data
            response_data["message"] = "Saved successfully"
            return Response(response_data, status=status.HTTP_201_CREATED)

        # Log errors for debugging
        print(f"❌ Validation errors: {serializer.errors}")
        print(f"Incoming data keys: {list(data.keys())}")
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # ======================================
    # GET → FETCH
    # ======================================
    properties = Property.objects.all().order_by('-id')
    serializer = PropertySerializer(properties, many=True)
    return Response(serializer.data)


# ======================================
# CSRF TOKEN
# ======================================
@ensure_csrf_cookie
def get_csrf(request):
    token = get_token(request)
    return JsonResponse({"csrfToken": token})