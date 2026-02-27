from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APITestCase
from rest_framework import status

class FHIRApiTests(APITestCase):
    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user(username="testuser", password="testpass123")
        # get token
        resp = self.client.post("/api/token/", {"username": "testuser", "password": "testpass123"}, format="json")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.access = resp.data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.access}")

    def test_patient_crud_and_observation(self):
        patient_payload = {
            "resourceType": "Patient",
            "identifier": [{"system": "https://hopital.fr/identifiers", "value": "11111111-1111-1111-1111-111111111111"}],
            "name": [{"family": "Doe", "given": ["John"]}],
            "gender": "male",
            "birthDate": "1999-01-01",
        }
        r = self.client.post("/api/patients/", patient_payload, format="json")
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)
        self.assertEqual(r.data["resourceType"], "Patient")
        pid = r.data["id"]

        obs_payload = {
            "patient_id": pid,
            "observation_type": "heart-rate",
            "value": "72.0",
            "unit": "bpm",
            "effective_date": timezone.now().isoformat(),
        }
        r2 = self.client.post("/api/observations/", obs_payload, format="json")
        self.assertEqual(r2.status_code, status.HTTP_201_CREATED)
        self.assertEqual(r2.data["resourceType"], "Observation")

        r3 = self.client.get(f"/api/patients/{pid}/observations/")
        self.assertEqual(r3.status_code, status.HTTP_200_OK)
        self.assertTrue(isinstance(r3.data, list))
