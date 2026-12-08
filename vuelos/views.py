from django.db import transaction
from django.db.models import F
from rest_framework.exceptions import ValidationError
from rest_framework.mixins import CreateModelMixin
from rest_framework.viewsets import ReadOnlyModelViewSet, GenericViewSet

from vuelos.filters import VueloFilterSet
from vuelos.models import Vuelo, VentaVuelo
from vuelos.serializers import VueloSerializer, VentaVueloSerializer


class VueloViewSet(ReadOnlyModelViewSet):
    queryset = Vuelo.objects.filter(disponibilidad__gt=0)
    serializer_class = VueloSerializer
    filterset_class = VueloFilterSet

    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)


class VentaVueloViewSet(CreateModelMixin, GenericViewSet):
    queryset = VentaVuelo.objects.all()
    serializer_class = VentaVueloSerializer

    def perform_create(self, serializer):
        vuelo_id = serializer.validated_data["vuelo"].pk

        with transaction.atomic():
            vuelo = Vuelo.objects.select_for_update().get(pk=vuelo_id)

            if vuelo.disponibilidad <= 0:
                raise ValidationError({"vuelo": "El vuelo no tiene disponibilidad."})

            serializer.save()
            vuelo.disponibilidad = F("disponibilidad") - 1
            vuelo.save(update_fields=["disponibilidad"])
