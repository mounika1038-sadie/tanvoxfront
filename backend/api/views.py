import json
from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.views.decorators.csrf import ensure_csrf_cookie

from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import (
    OwnerRegistration,
    Property,
    HostelDetails,
    ApartmentDetails,
    CommercialDetails,
    PropertyMedia,
    FloorRoomBed
)


# ======================================
# SAVE + FETCH PROPERTY
# ======================================
@api_view(['GET', 'POST'])
def echo(request):

    # ======================================
    # POST → SAVE
    # ======================================
    if request.method == 'POST':

        data = request.data

        try:
            # ----------------------
            # 1️⃣ Owner (Step 1)
            # ----------------------
            owner = OwnerRegistration.objects.create(
                name=data.get('name'),
                email=data.get('email'),
                phone=data.get('phone'),
                password=data.get('password'),
            )

            # ----------------------
            # 2️⃣ Property (Step 2)
            # ----------------------
            prop = Property.objects.create(
                owner=owner,
                stay_type=data.get("stay_type"),
                location=data.get("location"),
                bank_name=data.get("bank_name"),
                ifsc=data.get("ifsc"),
                account_no=data.get("account_no")
            )

            # ----------------------
            # 3️⃣ Type Specific Table
            # ----------------------
            stay_type = data.get("stay_type")

            if stay_type == "hostel":
                HostelDetails.objects.create(
                    property=prop,
                    hostel_name=data.get("hostel_name"),
                    hostel_type=data.get("hostel_type"),
                    wifi=data.get("wifi", False),
                    parking=data.get("parking", False),
                    lift=data.get("lift", False),
                    facilities=data.get("facilities", [])
                )

            elif stay_type == "apartment":
                ApartmentDetails.objects.create(
                    property=prop,
                    apartment_name=data.get("apartment_name"),
                    bhk=data.get("bhk"),
                    tenant_type=data.get("tenant_type"),
                    bedrooms=data.get("bedrooms"),
                    bathrooms=data.get("bathrooms"),
                    rent=data.get("rent")
                )

            elif stay_type == "commercial":
                CommercialDetails.objects.create(
                    property=prop,
                    property_name=data.get("property_name"),
                    usage=data.get("usage"),
                    area=data.get("area")
                )

            # ----------------------
            # 4️⃣ Media (documents/images)
            # ----------------------
            for img in data.get("images", []):
                PropertyMedia.objects.create(
                    property=prop,
                    image=img
                )

            # ----------------------
            # 5️⃣ Floors + Rooms (Step 3)
            # ----------------------
            for f in data.get("floors", []):
                floor_no = f.get("floor_no")
                for room in f.get("rooms", []):
                    FloorRoomBed.objects.create(
                        property=prop,
                        floor_no=floor_no,
                        room_no=room.get("room_no"),
                        beds=room.get("beds")
                    )

            return Response({
                "message": "Saved successfully",
                "property_id": prop.id
            })

        except Exception as e:
            return Response({"error": str(e)}, status=400)

    # ======================================
    # GET → FETCH
    # ======================================
    else:

        properties = Property.objects.all()
        result = []

        for p in properties:
            floors = FloorRoomBed.objects.filter(property=p)

            result.append({
                "id": p.id,
                "owner": p.owner.name,
                "stay_type": p.stay_type,
                "location": p.location,
                "floors": list(floors.values())
            })

        return Response(result)


# ======================================
# CSRF TOKEN
# ======================================
@ensure_csrf_cookie
def get_csrf(request):
    token = get_token(request)
    return JsonResponse({"csrfToken": token})

# from django.http import JsonResponse
# from django.middleware.csrf import get_token
# from django.views.decorators.csrf import ensure_csrf_cookie
# from .models import Registration

# from rest_framework.decorators import api_view
# from rest_framework.response import Response

# from .models import (
#     OwnerRegistration,
#     Registration,
#     Floor,
#     Room,
#     Flat,
#     CommercialSpace
# )


# @api_view(['GET', 'POST'])
# def echo(request):

#     # ==================================================
#     # ✅ POST → SAVE TO DATABASE
#     # ==================================================
#     if request.method == 'POST':

#         data = request.data

#         try:
#             # ----------------------
#             # 1. Create Owner
#             # ----------------------
#             owner = OwnerRegistration.objects.create(
#                 name=data["name"],
#                 email=data["email"],
#                 phone=data["phone"],
#                 password=data["password"]
#             )

#             # ----------------------
#             # 2. Create Registration
#             # ----------------------
#             reg = Registration.objects.create(
#                 owner=owner,
#                 stay_type=data["stay_type"],
#                 hostel_name=data.get("hostel_name"),
#                 hostel_type=data.get("hostel_type"),
#                 wifi=data.get("wifi", False),
#                 parking=data.get("parking", False),
#                 lift=data.get("lift", False),

#                 apartment_name=data.get("apartment_name"),
#                 bhk=data.get("bhk"),
#                 tenant_type=data.get("tenant_type"),

#                 commercial_name=data.get("commercial_name"),
#                 usage=data.get("usage"),

#                 location=data["location"],
#                 # our model field is `ffacilities` (TextField storing JSONified list)
#                 ffacilities=json.dumps(data.get("facilities", [])),

#                 bank_name=data["bank_name"],
#                 ifsc=data["ifsc"],
#                 account_no=data["account_no"]
#             )

#             # ----------------------
#             # 3. Floors + rooms/flats
#             # ----------------------
#             for f in data.get("floors", []):

#                 floor = Floor.objects.create(
#                     registration=reg,
#                     floor_no=f["floor_no"]
#                 )

#                 for room in f.get("rooms", []):
#                     Room.objects.create(
#                         floor=floor,
#                         room_no=room["room_no"],
#                         beds=room.get("beds", 1)
#                     )

#                 for flat in f.get("flats", []):
#                     Flat.objects.create(
#                         floor=floor,
#                         flat_no=flat["flat_no"],
#                         bhk=flat["bhk"]
#                     )

#                 for c in f.get("commercial_spaces", []):
#                     CommercialSpace.objects.create(
#                         floor=floor,
#                         area=c["area"],
#                         usage_type=c.get("usage_type")
#                     )

#             return Response({"message": "Saved successfully", "id": reg.id})

#         except Exception as e:
#             return Response({"error": str(e)}, status=400)

#     # ==================================================
#     # ✅ GET → FETCH FROM DATABASE
#     # ==================================================
#     else:

#         registrations = Registration.objects.all()

#         result = []

#         for r in registrations:

#             floors = []
#             for f in r.floors.all():

#                 floors.append({
#                     "floor_no": f.floor_no,
#                     "rooms": list(f.rooms.values()),
#                     "flats": list(f.flats.values()),
#                     "commercial_spaces": list(f.commercial_spaces.values())
#                 })

#             # parse the stored JSON string for facilities
#             try:
#                 facilities = json.loads(r.ffacilities or "[]")
#             except Exception:
#                 facilities = []

#             result.append({
#                 "id": r.id,
#                 "owner": r.owner.name,
#                 "stay_type": r.stay_type,
#                 "location": r.location,
#                 "wifi": r.wifi,
#                 "parking": r.parking,
#                 "facilities": facilities,
#                 "floors": floors
#             })

#         return Response(result)


# @ensure_csrf_cookie
# def get_csrf(request):
#     token = get_token(request)
#     return JsonResponse({"csrfToken": token})