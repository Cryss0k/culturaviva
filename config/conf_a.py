"""Configuración de la Parte A (DUEÑO: Pablo). Se importa al final de settings.py."""
from datetime import timedelta

# --- Idioma del admin (la rúbrica exige es-ES; settings.py tenía es-cl) ---
LANGUAGE_CODE = 'es-ES'
TIME_ZONE = 'America/Santiago'
USE_I18N = True

# --- JWT (SimpleJWT) ---
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=60),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=1),
    'AUTH_HEADER_TYPES': ('Bearer',),
}
