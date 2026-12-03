"""Configuración de la Parte B (DUEÑO: Cristian). Se importa al final de settings.py."""

REST_FRAMEWORK = {
    # JWT PRIMERO: así una petición sin credenciales responde 401 (no 403).
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework_simplejwt.authentication.JWTAuthentication',
        'rest_framework.authentication.SessionAuthentication',   # API navegable de DRF
    ],
    'COERCE_DECIMAL_TO_STRING': False,   # precio como número en el JSON
    # Sin paginación a propósito: el GET devuelve un arreglo simple.
}
