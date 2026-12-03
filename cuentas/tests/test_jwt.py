from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

JSON = 'application/json'


class JwtTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        get_user_model().objects.create_user('jwt_user', password='Clave12345!')

    def pedir_token(self, clave='Clave12345!'):
        return self.client.post(
            reverse('token_obtain_pair'), {'username': 'jwt_user', 'password': clave},
            content_type=JSON)

    def test_token_valido(self):
        r = self.pedir_token()
        self.assertEqual(r.status_code, 200)
        self.assertIn('access', r.json())
        self.assertIn('refresh', r.json())

    def test_credenciales_incorrectas_dan_401(self):
        self.assertEqual(self.pedir_token('mala').status_code, 401)

    def test_refresh_entrega_nuevo_access(self):
        refresh = self.pedir_token().json()['refresh']
        r = self.client.post(reverse('token_refresh'), {'refresh': refresh}, content_type=JSON)
        self.assertEqual(r.status_code, 200)
        self.assertIn('access', r.json())

    def test_verify_acepta_access_valido(self):
        access = self.pedir_token().json()['access']
        r = self.client.post(reverse('token_verify'), {'token': access}, content_type=JSON)
        self.assertEqual(r.status_code, 200)
