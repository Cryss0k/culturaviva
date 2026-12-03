"""Comando: python manage.py poblar_usuarios

Crea (de forma idempotente) el grupo 'Operadores' con permisos limitados sobre
Espectaculo (solo ver y cambiar) y el usuario 'operador1' (staff, NO superusuario).
Requiere haber ejecutado 'migrate'. Independiente de 'poblar_datos'.
"""
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from cuentas.models import Perfil

GRUPO = 'Operadores'
PERMISOS = ['view_espectaculo', 'change_espectaculo']   # sin add ni delete
OPERADOR = {
    'username': 'operador1', 'email': 'operador1@culturaviva.cl',
    'password': 'Operador12345!', 'first_name': 'Operador de Prueba',
    'rut': '12345678-5', 'telefono': '+56933333333',
}


class Command(BaseCommand):
    help = "Crea el grupo 'Operadores' y el usuario 'operador1' (permisos limitados)."

    @transaction.atomic
    def handle(self, *args, **opciones):
        permisos = Permission.objects.filter(
            content_type__app_label='catalogo', content_type__model='espectaculo',
            codename__in=PERMISOS)
        if permisos.count() != len(PERMISOS):
            raise CommandError('Faltan permisos de catalogo. Ejecuta "python manage.py migrate".')

        grupo, _ = Group.objects.get_or_create(name=GRUPO)
        grupo.permissions.set(permisos)

        User = get_user_model()
        usuario, _ = User.objects.get_or_create(username=OPERADOR['username'])
        usuario.email = OPERADOR['email']
        usuario.first_name = OPERADOR['first_name']
        usuario.is_staff = True          # necesario para entrar al admin
        usuario.is_superuser = False     # SIN privilegios de superusuario
        usuario.set_password(OPERADOR['password'])
        usuario.save()
        usuario.groups.set([grupo])

        Perfil.objects.update_or_create(
            usuario=usuario,
            defaults={'rut': OPERADOR['rut'], 'telefono': OPERADOR['telefono'],
                      'rol_institucional': Perfil.Rol.BOLETERIA})

        self.stdout.write(self.style.SUCCESS(
            f"Listo: grupo '{GRUPO}' ({', '.join(PERMISOS)}) y usuario "
            f"'{OPERADOR['username']}' / '{OPERADOR['password']}'."))
