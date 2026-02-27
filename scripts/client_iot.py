import time
import random
import requests
from datetime import datetime, timezone

# === Paramètres ===
BASE_URL = "http://127.0.0.1:8000"
USERNAME = "admin"
PASSWORD = "admin"
PATIENT_ID = 1
INTERVAL_SECONDS = 10

OBS_TYPES = [
    ("heart-rate", "bpm", (55, 110)),
    ("temperature", "Cel", (36.0, 39.0)),
    ("weight", "kg", (45, 120)),
]

def get_token():
    r = requests.post(f"{BASE_URL}/api/token/", json={"username": USERNAME, "password": PASSWORD})
    r.raise_for_status()
    return r.json()["access"]

def post_observation(token, obs_type, unit, value):
    payload = {
        "patient_id": PATIENT_ID,
        "observation_type": obs_type,
        "value": str(round(value, 2)),
        "unit": unit,
        "effective_date": datetime.now(timezone.utc).isoformat(),
    }
    r = requests.post(
        f"{BASE_URL}/api/observations/",
        json=payload,
        headers={"Authorization": f"Bearer {token}"},
        timeout=10,
    )
    r.raise_for_status()
    return r.json()

def main():
    token = get_token()
    print("JWT acquired.")

    while True:
        obs_type, unit, (lo, hi) = random.choice(OBS_TYPES)
        value = random.uniform(lo, hi)
        out = post_observation(token, obs_type, unit, value)
        print("sent:", out.get("resourceType"), out.get("id"), obs_type, value, unit)
        time.sleep(INTERVAL_SECONDS)

if __name__ == "__main__":
    main()
