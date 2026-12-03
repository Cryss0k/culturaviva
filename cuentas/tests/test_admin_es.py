from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from catalogo.tests.factories import crear_espectaculo


class OperadorYAdminEspanolTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('poblar_usuarios', verbosity=0)
        cls.espectaculo = crear_espectaculo()

    def test_operador_no_es_superusuario_y_esta_en_su_grupo(self):
        u = get_user_model().objects.get(username='operador1')
        self.assertTrue(u.is_staff)
        self.assertFalse(u.is_superuser)
        self.assertTrue(u.groups.filter(name='Operadores').exists())

    def test_poblar_usuarios_es_idempotente(self):
        call_command('poblar_usuarios', verbosity=0)
        self.assertEqual(get_user_model().objects.filter(username='operador1').count(), 1)

    def test_operador_ve_y_edita_pero_no_agrega_ni_elimina(self):
        self.client.login(username='operador1', password='Operador12345!')
        e = self.espectaculo
        self.assertEqual(self.client.get(reverse('admin:catalogo_espectaculo_changelist')).status_code, 200)
        self.assertEqual(self.client.get(reverse('admin:catalogo_espectaculo_change', args=[e.pk])).status_code, 200)
        self.assertEqual(self.client.get(reverse('admin:catalogo_espectaculo_add')).status_code, 403)
        self.assertEqual(self.client.get(reverse('admin:catalogo_espectaculo_delete', args=[e.pk])).status_code, 403)

    def test_admin_en_espanol(self):
        r = self.client.get(reverse('admin:login'))
        self.assertContains(r, 'Contraseña')

    def test_bienvenida_personalizada(self):
        self.client.login(username='operador1', password='Operador12345!')
        r = self.client.get(reverse('admin:index'))
        self.assertContains(r, 'Bienvenido/a')
        self.assertContains(r, 'CulturaViva Producciones')
