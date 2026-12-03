"""Vistas de la API REST de espectáculos (DUEÑO: Cristian)."""
from django.shortcuts import render
from rest_framework import viewsets
from rest_framework.permissions import AllowAny

from .models import Espectaculo, Genero
from .serializers import EspectaculoSerializer


class EspectaculoViewSet(viewsets.ModelViewSet):
    """CRUD completo: list/create/retrieve/update/partial_update/destroy."""

    queryset = Espectaculo.objects.select_related('genero').order_by('fecha_funcion')
    serializer_class = EspectaculoSerializer

    # >>> PUNTO DE INTEGRACIÓN JWT (ítem 4.2) <<<
    # La evaluación pide NO proteger la vista de entrada. En la revisión el docente
    # pedirá cambiar esta línea por: permission_classes = [IsAuthenticated]
    permission_classes = [AllowAny]


def demo(request):
    """Página del front que consume la API (se sirve desde Django: mismo origen, sin CORS)."""
    generos = Genero.objects.filter(activo=True)
    return render(request, 'catalogo/api_demo.html', {'generos': generos})
