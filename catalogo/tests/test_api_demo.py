"""Prueba de la página del front que consume la API (DUEÑO: Cristian)."""
from django.test import TestCase

from .factories import crear_genero


class ApiDemoTest(TestCase):
    def test_demo_responde_200_con_los_generos_y_el_punto_de_login(self):
        crear_genero('Teatro')
        r = self.client.get('/api/demo/')
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'Teatro')
        self.assertContains(r, 'id="cv-login"')
        self.assertContains(r, 'api_demo.js')
