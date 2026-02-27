from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters import rest_framework as filters
from rest_framework.permissions import IsAuthenticated

from .models import Patient, Observation
from .serializers import PatientFHIRSerializer, ObservationFHIRSerializer
from .validators import validate_fhir_resource

class PatientViewSet(viewsets.ModelViewSet):
    queryset = Patient.objects.all().order_by("-created_at")
    serializer_class = PatientFHIRSerializer
    filter_backends = [filters.DjangoFilterBackend]
    filterset_fields = ["gender", "family_name"]
    permission_classes = [IsAuthenticated]

    @action(detail=True, methods=["get"])
    def observations(self, request, pk=None):
        obs = self.get_object().observations.all()
        if date_from := request.query_params.get("date_from"):
            obs = obs.filter(effective_date__gte=date_from)
        if date_to := request.query_params.get("date_to"):
            obs = obs.filter(effective_date__lte=date_to)
        return Response(ObservationFHIRSerializer(obs, many=True).data)

    def perform_create(self, serializer):
        # Revalider en FHIR après création (optionnel)
        instance = serializer.save()
        serializer.to_representation(instance)  # ensure representable
        return instance

    def perform_update(self, serializer):
        instance = serializer.save()
        serializer.to_representation(instance)
        return instance


class ObservationFilter(filters.FilterSet):
    class Meta:
        model = Observation
        fields = {
            "patient": ["exact"],
            "observation_type": ["exact"],
            "effective_date": ["gte", "lte", "exact"],
            "value": ["gte", "lte"],
        }


class ObservationViewSet(viewsets.ModelViewSet):
    queryset = Observation.objects.select_related("patient").all().order_by("-effective_date")
    serializer_class = ObservationFHIRSerializer
    filter_backends = [filters.DjangoFilterBackend]
    filterset_class = ObservationFilter
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        instance = serializer.save()
        # Validation stricte FHIR sur la représentation générée
        fhir_payload = self.get_serializer(instance).data
        validate_fhir_resource(fhir_payload, resource_type="Observation")
        return instance

    def perform_update(self, serializer):
        instance = serializer.save()
        fhir_payload = self.get_serializer(instance).data
        validate_fhir_resource(fhir_payload, resource_type="Observation")
        return instance
