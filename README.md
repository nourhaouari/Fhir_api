# TP : API d'Interopérabilité Médicale avec Django REST Framework & FHIR

Ce projet implémente une API REST sécurisée et filtrable, conforme au standard **HL7 FHIR** pour :
- **Patient** (FHIR `Patient`)
- **Observation** (FHIR `Observation`)

Conformément au sujet, on utilise : DRF, django-filter, JWT (simplejwt), Swagger (drf-spectacular), et **validation stricte FHIR** via `fhir.resources`. fileciteturn1file0

## 1) Installation

### Windows
```bash
mkdir tp-fhir-api && cd tp-fhir-api
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### Linux/Mac
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## 2) Migrations + superuser
```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

## 3) Lancer le serveur
```bash
python manage.py runserver
```

- Swagger UI : `http://127.0.0.1:8000/api/docs/` fileciteturn1file1
- Schema OpenAPI : `http://127.0.0.1:8000/api/schema/` fileciteturn1file1

## 4) Auth JWT
Obtenir un token :
```bash
curl -X POST http://127.0.0.1:8000/api/token/ -H "Content-Type: application/json" \
  -d "{\"username\": \"admin\", \"password\": \"admin\"}"
```

## 5) Endpoints
- `/api/patients/` CRUD (réponse FHIR Patient)
- `/api/observations/` CRUD (réponse FHIR Observation)
- `/api/patients/{id}/observations/` (action custom, filtrable par `date_from`, `date_to`) fileciteturn1file1

## 6) Exemple payload FHIR Patient (POST /api/patients/)
```json
{
  "resourceType": "Patient",
  "identifier": [{"system":"https://hopital.fr/identifiers","value":"11111111-1111-1111-1111-111111111111"}],
  "name": [{"family":"Doe","given":["John"]}],
  "gender": "male",
  "birthDate": "1999-01-01"
}
```

## 7) Exemple création Observation (POST /api/observations/)
> Ici l'entrée est "interne" (avec `patient_id`) comme dans le TP, et la sortie est FHIR Observation. fileciteturn1file2
```json
{
  "patient_id": 1,
  "observation_type": "heart-rate",
  "value": "72.0",
  "unit": "bpm",
  "effective_date": "2026-02-27T10:00:00+00:00"
}
```

## 8) Simulation & tests (scripts)
- Simulation IoT :
  ```bash
  python scripts/client_iot.py
  ```
- Tests API (via requests) :
  ```bash
  python scripts/test_api.py
  ```
- Tests Django :
  ```bash
  python manage.py test
  ```

## Notes DB
Le TP installe `psycopg2-binary` (PostgreSQL), mais ce projet démarre sur SQLite pour être plug-and-play.
Vous pouvez basculer vers PostgreSQL en modifiant `config/settings.py`.
