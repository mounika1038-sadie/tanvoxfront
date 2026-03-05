from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.response import Response
from rest_framework import status
from django.http import JsonResponse
from django.views.decorators.csrf import ensure_csrf_cookie

import json   # used for fallback parsing of raw body

from .models import Property
from .serializers import CompleteRegistrationSerializer, PropertySerializer


@api_view(['GET', 'POST'])
@parser_classes([MultiPartParser, FormParser, JSONParser])
def echo(request):
    # a single endpoint used for both debugging and registrations

    if request.method == 'POST':
        # log content type so we can diagnose bad headers
        ct = request.META.get('CONTENT_TYPE') or request.content_type
        print(f"DEBUG: Incoming CONTENT_TYPE -> {ct}")

        try:
            data = request.data.copy()
        except Exception as pe:  # could be ParseError or others
            # fallback handling when parsing fails
            body_preview = None
            try:
                body_preview = request.body[:1000]
            except Exception:
                body_preview = b'<unavailable>'
            print("❌ Multipart parse error:", str(pe))
            print(f"DEBUG: CONTENT_TYPE={ct}")
            print(f"DEBUG: Request META keys: {list(request.META.keys())[:30]}")
            print(f"DEBUG: Body preview (first 1000 bytes): {body_preview}")

            # try to sniff boundary and reparse
            if 'Invalid boundary' in str(pe):
                try:
                    import re, io
                    m = re.search(b"^--([0-9A-Za-z'()+_,./:=?-]+)", request.body)
                    if m:
                        boundary = m.group(1).decode('utf-8')
                        fake_ct = f"multipart/form-data; boundary={boundary}"
                        print(f"⚠️ Re-parsing with boundary {boundary}")
                        parser = MultiPartParser()
                        fake_meta = request.META.copy()
                        fake_meta['CONTENT_TYPE'] = fake_ct
                        data_part, files_part = parser.parse(fake_meta, io.BytesIO(request.body), request.upload_handlers)
                        data = data_part.copy()
                        for k, v in files_part.items():
                            data[k] = v
                        print("⚠️ Manual multipart parse succeeded")
                    else:
                        raise ValueError("couldn't locate boundary")
                except Exception as e:
                    print("❌ manual parse failed:", e)
            # if still no data, try JSON fallback
            try:
                if isinstance(body_preview, (bytes, bytearray)) and body_preview.strip().startswith(b'{'):
                    parsed = json.loads(request.body.decode('utf-8'))
                    print('⚠️ Fallback: parsed raw body as JSON after multipart parse error')
                    data = parsed
                else:
                    return Response({
                        'detail': 'Multipart parse error - check Content-Type and boundary',
                        'content_type': ct,
                    }, status=status.HTTP_400_BAD_REQUEST)
            except Exception as e:
                print('❌ Fallback JSON parse failed:', e)
                return Response({
                    'detail': 'Multipart parse error - check Content-Type and boundary',
                    'content_type': ct,
                }, status=status.HTTP_400_BAD_REQUEST)

        print(f"DEBUG: All incoming data keys: {list(data.keys())}")
        print(f"DEBUG: All incoming files keys: {list(request.FILES.keys())}")

        # ----- normalization helpers ------------------------------------------------
        def _flatten(prefix):
            if prefix in data and isinstance(data[prefix], dict):
                for k, v in data[prefix].items():
                    if prefix == 'owner':
                        data[f'owner_{k}'] = v
                    else:
                        data[k] = v
                data.pop(prefix, None)

        _flatten('owner')
        _flatten('property')
        for key in ['hostel_details', 'apartment_details', 'commercial_details']:
            _flatten(key)

        # boolean flags like wifi/parking should become facilities entries
        facs = data.get('facilities', []) or []
        for flag in list(data.keys()):
            if flag in ['wifi', 'parking', 'lift', 'power_backup', 'security']:
                if data.get(flag):
                    if flag not in facs:
                        facs.append(flag)
                data.pop(flag, None)
        if facs:
            data['facilities'] = facs

        print(f"DEBUG: Normalized data keys: {list(data.keys())}")

        # handle multiple images
        if request.FILES:
            collected = []
            for k in ['images', 'homePics', 'home_pics', 'owner_property_photos']:
                if k in request.FILES:
                    try:
                        collected.extend(request.FILES.getlist(k))
                    except Exception:
                        collected.append(request.FILES.get(k))
            if 'image' in request.FILES and not collected:
                collected.append(request.FILES.get('image'))
            if collected:
                data.setlist('images', collected)
            # map identity and property docs as earlier
            for k in ['identity_proof','identityProof','identity','owner_img_field']:
                if k in request.FILES:
                    data['identity_proof'] = request.FILES.get(k); break
            for k in ['property_document','property','propertyDoc','owner_ship_proof']:
                if k in request.FILES:
                    data['property_document'] = request.FILES.get(k); break
            for key, f in request.FILES.items():
                print(f"DEBUG: file {key}: name={f.name}, size={getattr(f,'size','?')}")

        serializer = CompleteRegistrationSerializer(data=data)
        if serializer.is_valid():
            prop = serializer.save()
            response_data = PropertySerializer(prop).data
            response_data['message'] = 'Saved successfully'
            return Response(response_data, status=status.HTTP_201_CREATED)
        print('❌ Validation errors:', serializer.errors)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # GET case remains unchanged
    props = Property.objects.all().order_by('-id')
    serializer = PropertySerializer(props, many=True)
    return Response(serializer.data)



@ensure_csrf_cookie
def get_csrf(request):
    return JsonResponse({"message": "CSRF cookie set"})