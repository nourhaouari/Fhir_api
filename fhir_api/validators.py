from fhir.resources.patient import Patient as FHIRPatient
from fhir.resources.observation import Observation as FHIRObservation
from rest_framework.exceptions import ValidationError

def validate_fhir_resource(data, resource_type: str = "Patient") -> bool:
    """Validation stricte via fhir.resources (HL7 FHIR R4)."""
    try:
        if resource_type == "Patient":
            FHIRPatient(**data)
        elif resource_type == "Observation":
            FHIRObservation(**data)
        else:
            raise ValidationError({"resource_type": f"Unsupported: {resource_type}"})
        return True
    except ValidationError:
        raise
    except Exception as e:
        raise ValidationError({"fhir_validation": str(e)})
