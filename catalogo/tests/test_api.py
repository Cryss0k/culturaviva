"""Pruebas de la API REST de espectáculos (DUEÑO: Cristian)."""
from unittest.mock import patch

from django.test import TestCase
from rest_framework.permissions import IsAuthenticated

from catalogo.models import Espectaculo
from catalogo.views import EspectaculoViewSet

from .factories import crear_espectaculo, crear_genero

JSON = 'application/json'
URL = '/api/espectaculos/'


class EspectaculoApiTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.genero = crear_genero()

    def datos(self, **extra):
        d = {
            'genero': self.genero.pk, 'codigo': 'API-001', 'titulo': 'Obra API',
            'descripcion': 'Descripción', 'elenco': 'Elenco', 'sala': 'Sala Principal',
            'fecha_funcion': '2027-05-01T20:30', 'duracion_minutos': 90, 'aforo': 100,
            'entradas_disponibles': 80, 'precio_entrada': 9000, 'estado': 'disponible',
            'activo': True,
        }
        d.update(extra)
        return d

    def test_post_crea_201_y_genera_slug(self):
        r = self.client.post(URL, self.datos(), content_type=JSON)
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.json()['slug'], 'obra-api')
        self.assertTrue(Espectaculo.objects.filter(codigo='API-001').exists())

    def test_post_con_titulo_repetido_genera_slug_distinto(self):
        self.client.post(URL, self.datos(), content_type=JSON)
        r = self.client.post(URL, self.datos(codigo='API-002'), content_type=JSON)
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.json()['slug'], 'obra-api-2')

    def test_post_rechaza_entradas_mayores_al_aforo(self):
        r = self.client.post(URL, self.datos(entradas_disponibles=500), content_type=JSON)
        self.assertEqual(r.status_code, 400)
        self.assertIn('entradas_disponibles', r.json())

    def test_post_rechaza_codigo_con_formato_invalido(self):
        r = self.client.post(URL, self.datos(codigo='abc'), content_type=JSON)
        self.assertEqual(r.status_code, 400)
        self.assertIn('codigo', r.json())

    def test_get_lista_devuelve_arreglo(self):
        crear_espectaculo()
        r = self.client.get(URL)
        self.assertEqual(r.status_code, 200)
        self.assertIsInstance(r.json(), list)
        self.assertEqual(len(r.json()), 1)

    def test_get_detalle(self):
        e = crear_espectaculo()
        r = self.client.get(f'{URL}{e.pk}/')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()['codigo'], e.codigo)
        self.assertEqual(r.json()['genero_nombre'], e.genero.nombre)

    def test_get_detalle_inexistente_404(self):
        self.assertEqual(self.client.get(f'{URL}99999/').status_code, 404)

    def test_put_actualiza(self):
        e = crear_espectaculo()
        r = self.client.put(f'{URL}{e.pk}/', self.datos(codigo=e.codigo, titulo='Nuevo título'),
                            content_type=JSON)
        self.assertEqual(r.status_code, 200)
        e.refresh_from_db()
        self.assertEqual(e.titulo, 'Nuevo título')

    def test_patch_actualiza_parcialmente(self):
        e = crear_espectaculo()
        r = self.client.patch(f'{URL}{e.pk}/', {'precio_entrada': 11000}, content_type=JSON)
        self.assertEqual(r.status_code, 200)
        e.refresh_from_db()
        self.assertEqual(e.precio_entrada, 11000)

    def test_patch_rechaza_disponibles_mayores_al_aforo_actual(self):
        e = crear_espectaculo(aforo=100, entradas_disponibles=50)
        r = self.client.patch(f'{URL}{e.pk}/', {'entradas_disponibles': 101}, content_type=JSON)
        self.assertEqual(r.status_code, 400)

    def test_delete_204(self):
        e = crear_espectaculo()
        self.assertEqual(self.client.delete(f'{URL}{e.pk}/').status_code, 204)
        self.assertFalse(Espectaculo.objects.filter(pk=e.pk).exists())

    def test_con_isauthenticated_sin_token_da_401(self):
        with patch.object(EspectaculoViewSet, 'permission_classes', [IsAuthenticated]):
            self.assertEqual(self.client.get(URL).status_code, 401)
