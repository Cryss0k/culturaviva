"""Serializador de la API de espectáculos (DUEÑO: Cristian)."""
from django.utils.text import slugify
from rest_framework import serializers

from .models import Espectaculo


class EspectaculoSerializer(serializers.ModelSerializer):
    """JSON de Espectaculo. El slug se autogenera; la imagen queda fuera de la API."""

    genero_nombre = serializers.CharField(source='genero.nombre', read_only=True)

    class Meta:
        model = Espectaculo
        fields = [
            'id', 'genero', 'genero_nombre', 'codigo', 'slug', 'titulo', 'descripcion',
            'elenco', 'sala', 'fecha_funcion', 'duracion_minutos', 'aforo',
            'entradas_disponibles', 'precio_entrada', 'estado', 'activo',
            'creado', 'actualizado',
        ]
        read_only_fields = ['slug', 'creado', 'actualizado']

    def validate(self, attrs):
        """DRF no ejecuta Model.clean(): repetimos la regla entradas <= aforo (vale para PATCH)."""
        aforo = attrs.get('aforo', getattr(self.instance, 'aforo', None))
        disponibles = attrs.get('entradas_disponibles',
                                getattr(self.instance, 'entradas_disponibles', None))
        if aforo is not None and disponibles is not None and disponibles > aforo:
            raise serializers.ValidationError(
                {'entradas_disponibles': 'Las entradas disponibles no pueden superar el aforo.'})
        return attrs

    @staticmethod
    def _slug_unico(titulo):
        """Genera un slug a partir del título y agrega -2, -3... si ya existe."""
        base = slugify(titulo)[:150] or 'espectaculo'
        slug, n = base, 2
        while Espectaculo.objects.filter(slug=slug).exists():
            slug = f'{base}-{n}'
            n += 1
        return slug

    def create(self, validated_data):
        validated_data['slug'] = self._slug_unico(validated_data['titulo'])
        return super().create(validated_data)
