import requests
from datetime import datetime, timedelta, timezone

BASE_URL = "http://127.0.0.1:8000"
USERNAME = "admin"
PASSWORD = "admin"

def token():
    r = requests.post(f"{BASE_URL}/api/token/", json={"username": USERNAME, "password": PASSWORD})
    r.raise_for_status()
    return r.json()["access"]

def auth_headers(t):
    return {"Authorization": f"Bearer {t}"}

def main():
    t = token()

    # Create patient (FHIR payload)
    patient = {
        "resourceType": "Patient",
        "identifier": [{"system": "https://hopital.fr/identifiers", "value": "22222222-2222-2222-2222-222222222222"}],
        "name": [{"family": "Ben", "given": ["Nour"]}],
        "gender": "female",
        "birthDate": "2002-02-02",
    }
    r = requests.post(f"{BASE_URL}/api/patients/", json=patient, headers=auth_headers(t))
    r.raise_for_status()
    p = r.json()
    assert p["resourceType"] == "Patient"
    pid = p["id"]
    print("patient created:", pid)

    # Create observation
    now = datetime.now(timezone.utc)
    obs = {
        "patient_id": pid,
        "observation_type": "heart-rate",
        "value": "80",
        "unit": "bpm",
        "effective_date": now.isoformat(),
    }
    r2 = requests.post(f"{BASE_URL}/api/observations/", json=obs, headers=auth_headers(t))
    r2.raise_for_status()
    o = r2.json()
    assert o["resourceType"] == "Observation"
    print("observation created:", o["id"])

    # Filter observations by patient
    r3 = requests.get(f"{BASE_URL}/api/observations/?patient={pid}", headers=auth_headers(t))
    r3.raise_for_status()
    print("observations filtered count:", r3.json().get("count"))

    # Patient observations action with date range
    date_from = (now - timedelta(days=1)).isoformat()
    date_to = (now + timedelta(days=1)).isoformat()
    r4 = requests.get(f"{BASE_URL}/api/patients/{pid}/observations/?date_from={date_from}&date_to={date_to}", headers=auth_headers(t))
    r4.raise_for_status()
    data = r4.json()
    assert isinstance(data, list)
    print("patient observations action:", len(data))

    print("OK")

if __name__ == "__main__":
    main()
