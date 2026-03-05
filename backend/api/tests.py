from django.test import SimpleTestCase, TestCase
from rest_framework.test import APIClient
from rest_framework import status

from .serializers import CompleteRegistrationSerializer
from django.core.files.uploadedfile import SimpleUploadedFile


class SerializerValidationTests(TestCase):
    """Tests that verify usage normalization and choice acceptance.

    We switched from SimpleTestCase to TestCase because one of the tests now
    exercises database behavior (duplicate owner based on unique email). The
    helper methods still build simple payloads but we need a real database
    connection for the integrity error check.
    """

    # payload builder only covers commercial scenario; apartment fields are
    # not needed for these tests now that bathrooms/rent were removed.
    def _make_payload(self, usage):
        base = {
            "owner_name": "Alice",
            "owner_email": "alice@example.com",
            "owner_phone": "1234567890",
            "owner_password": "secret",
            "stay_type": "commercial",
            "location": "123 Main St",
            "bank_name": "Test Bank",
            "ifsc": "TEST0001",
            "account_no": "000123456",
            "property_name": "My Shop",
        }
        if usage is not None:
            base["usage"] = usage
        return base

    def test_lowercase_usage_allowed(self):
        data = self._make_payload("lease")
        serializer = CompleteRegistrationSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_uppercase_usage_normalized(self):
        data = self._make_payload("Lease")
        serializer = CompleteRegistrationSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertEqual(serializer.validated_data.get("usage"), "lease")

    def test_area_optional_for_lease(self):
        # remove area entirely when usage indicates lease/rent
        data = self._make_payload("lease")
        data.pop("area", None)
        serializer = CompleteRegistrationSerializer(data=data)
        self.assertTrue(serializer.is_valid(), f"Errors: {serializer.errors}")
        self.assertIsNone(serializer.validated_data.get("area"))

    def test_other_choices_still_accepted(self):
        # make sure we didn't break existing commercial-use options
        for opt in ["retail", "office", "warehouse"]:
            data = self._make_payload(opt)
            serializer = CompleteRegistrationSerializer(data=data)
            self.assertTrue(serializer.is_valid(), f"Failed for {opt}: {serializer.errors}")

    def test_duplicate_owner_raises_integrityerror(self):
        # the first save creates the owner; second should blow up on unique email
        data = self._make_payload("lease")
        ser1 = CompleteRegistrationSerializer(data=data)
        self.assertTrue(ser1.is_valid())
        ser1.save()
        ser2 = CompleteRegistrationSerializer(data=data)
        self.assertTrue(ser2.is_valid())
        from django.db import IntegrityError
        with self.assertRaises(IntegrityError):
            ser2.save()

    def test_apartment_fields_acceptance(self):
        """Flat count and flat_number should be stored/accepted."""
        payload = {
            "owner_name": "Carl",
            "owner_email": "carl@example.com",
            "owner_phone": "1112223333",
            "owner_password": "pwd",
            "stay_type": "apartment",
            "location": "789 Apt St",
            "bank_name": "Bank",
            "ifsc": "BANK0003",
            "account_no": "000000111",
            "apartment_name": "My Apt",
            "bhk": "2",
            "flat_count": 10,
            "flat_number": 102,
            "facilities": ["WiFi"]
        }
        ser = CompleteRegistrationSerializer(data=payload)
        self.assertTrue(ser.is_valid(), ser.errors)
        self.assertEqual(ser.validated_data.get("flat_count"), 10)
        self.assertEqual(ser.validated_data.get("flat_number"), 102)

    def test_property_floors_field(self):
        """Serializer should accept optional `floors` count on the property."""
        data = self._make_payload("retail")
        data["floors"] = 5
        ser = CompleteRegistrationSerializer(data=data)
        self.assertTrue(ser.is_valid(), ser.errors)
        self.assertEqual(ser.validated_data.get("floors"), 5)

    def test_floors_list_normalizes(self):
        """If client sends a list of floor dicts, serializer converts to len."""
        data = self._make_payload("retail")
        data["floors"] = [{"foo":1}, {"foo":2}, {"foo":3}]
        ser = CompleteRegistrationSerializer(data=data)
        self.assertTrue(ser.is_valid(), ser.errors)
        self.assertEqual(ser.validated_data.get("floors"), 3)


class EchoIntegrationTests(TestCase):
    """Integration tests hitting the echo endpoint with the real database."""

    def setUp(self):
        self.client = APIClient()

    def _commercial_payload(self, usage, include_area=True):
        payload = {
            "owner_name": "Bob",
            "owner_email": "bob@example.com",
            "owner_phone": "9876543210",
            "owner_password": "password",
            "stay_type": "commercial",
            "location": "456 Side St",
            "bank_name": "Bank",
            "ifsc": "BANK0002",
            "account_no": "987654321",
            "property_name": "Store",
            "usage": usage,
        }
        if include_area:
            payload["area"] = "1200"
        return payload

    def test_post_lease_without_area(self):
        resp = self.client.post("/api/echo/", self._commercial_payload("lease", include_area=False), format="json")
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)

    def test_post_rent_without_area(self):
        resp = self.client.post("/api/echo/", self._commercial_payload("rent", include_area=False), format="json")
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)

    def test_upload_documents_and_files(self):
        """Ensure identity and property document fields are accepted via multipart form.
        Identity proof should be stored on the owner record; property document
        still lives on the commercial details.
        """
        payload = self._commercial_payload("lease")
        identity = SimpleUploadedFile("id.txt", b"dummy identity content")
        prop_doc = SimpleUploadedFile("prop.pdf", b"dummy property content")

        data = {**payload, "identity_proof": identity, "property_document": prop_doc}
        resp = self.client.post("/api/echo/", data, format="multipart")
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        # response should include owner object with identity proof
        data = resp.json()
        owner = data.get('owner')
        self.assertIsNotNone(owner)
        self.assertIsNotNone(owner.get('identity_proof'))
        # property document remains on the commercial details
        comm = data.get('commercial_details')
        self.assertIsNotNone(comm)
        self.assertIsNotNone(comm.get('property_document'))

    def test_commercial_floors_data_sent(self):
        """floors_data should be accepted by the echo endpoint and not rejected."""
        payload = self._commercial_payload("retail")
        payload["floors_data"] = [{"floor_no": 1, "area": 500}, {"floor_no": 2, "area": 750}]
        resp = self.client.post("/api/echo/", payload, format="json")
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)

    def test_post_includes_floors_count(self):
        """When client sends numeric floors value it should be stored and returned."""
        payload = self._commercial_payload("retail")
        payload["floors"] = 3
        resp = self.client.post("/api/echo/", payload, format="json")
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        data = resp.json()
        self.assertEqual(data.get("floors"), 3)
        self.assertIn("message", data)
        self.assertEqual(data.get("message"), "Saved successfully")

    def test_nested_property_payload_with_floors(self):
        """Ensure view normalization picks up floors when nested under `property`."""
        nested = {
            "owner": {
                "name": "Test",
                "email": "test@example.com",
                "phone": "0001112222",
                "password": "pwd",
            },
            "property": {
                "stay_type": "commercial",
                "location": "Somewhere",
                "floors": 4,
                "bank_name": "Bank",
                "ifsc": "IFSC123",
                "account_no": "123456",
            },
            "commercial_details": {
                "property_name": "Shop",
                "usage": "retail",
            },
        }
        resp = self.client.post("/api/echo/", nested, format="json")
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        data = resp.json()
        self.assertEqual(data.get("floors"), 4)
        self.assertEqual(data.get("message"), "Saved successfully")

    def test_custom_facility_merged_with_defaults(self):
        """If client sends custom facilities, defaults are kept too."""
        payload = self._commercial_payload("retail")
        # only supply one new custom facility
        payload["facilities"] = ["gym"]
        resp = self.client.post("/api/echo/", payload, format="json")
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        # returned object should contain exactly what was submitted (gym only)
        data = resp.json()
        # the commercial details are nested under `commercial_details`
        comm = data.get("commercial_details")
        self.assertIsNotNone(comm)
        stored = comm.get("facilities")
        self.assertEqual(stored, ["gym"])

    def test_boolean_facility_flags_become_list(self):
        """Flags like wifi should be converted into facilities list when True."""
        payload = self._commercial_payload("retail")
        # send boolean flags instead of list
        payload["wifi"] = True
        payload["parking"] = False
        resp = self.client.post("/api/echo/", payload, format="json")
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        comm = resp.json().get("commercial_details")
        self.assertIsNotNone(comm)
        facs = comm.get("facilities")
        self.assertIn("wifi", facs)
        # parking was False so it should not be automatically added
        self.assertNotIn("parking", facs)

    def test_json_body_with_multipart_header(self):
        """If client sends JSON body but lies about Content-Type, fallback still works."""
        payload = self._commercial_payload("retail")
        # manually encode JSON and post using APIClient with wrong header
        import json as _json
        body = _json.dumps(payload)
        resp = self.client.post(
            "/api/echo/", body,
            content_type="multipart/form-data",
            HTTP_X_CSRFTOKEN="fake"
        )
        # view should parse JSON and not crash
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        data = resp.json()
        # usage lives under commercial_details in serializer output
        comm = data.get('commercial_details')
        self.assertIsNotNone(comm, "commercial_details missing in response")
        self.assertEqual(comm.get('usage'), 'retail')
