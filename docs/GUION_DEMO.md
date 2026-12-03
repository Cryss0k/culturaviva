# Guion de la presentación · Evaluación 4 (≈10 min)

Antes de empezar: `python manage.py migrate && python manage.py poblar_datos && python manage.py poblar_usuarios && python manage.py runserver`.

1. **Pablo · Admin (3 min):** `/admin/` en español con la bienvenida → login `admin` / `Admin12345!` → crear y editar un Espectáculo → cerrar sesión → login `operador1` / `Operador12345!` → mostrar que **no** hay «Añadir» ni «Eliminar» → explicar el grupo `Operadores` y sus permisos (`view`, `change`).
2. **Cristian · API (3 min):** API navegable de DRF o Postman: **POST (201) → GET (200) → PUT/PATCH (200) → DELETE (204)**, con un caso de error 400. Explicar serializer, ViewSet y router.
3. **Cristian · Front (2 min):** `/api/demo/`: listar (GET), crear (POST), editar (PUT), eliminar (DELETE).
4. **Cuando el docente lo pida (2 min):** **Cristian** cambia `AllowAny` → `IsAuthenticated` en `catalogo/api_views.py` y recarga el servidor → el front muestra **401** → **Pablo** inicia sesión desde el front (`/api/auth/token/`) y explica `access`/`refresh` → todo vuelve a funcionar.

## Preguntas probables del docente

- **¿Qué es un serializer?** Convierte instancias del modelo ↔ JSON y valida los datos de entrada.
- **¿Diferencia entre `ModelViewSet` y `@api_view`?** El ViewSet trae las 6 acciones CRUD y el router genera las URLs.
- **¿Por qué `access` y `refresh`?** El `access` dura poco (60 min) y se envía en cada petición; el `refresh` (1 día) sirve para pedir un `access` nuevo.
- **¿Qué pasa sin token?** 401 con `IsAuthenticated`.
- **¿Por qué `credentials: 'omit'`?** Evita que la cookie de sesión active la verificación CSRF de `SessionAuthentication`.
- **¿401 o 403?** 401 = no autenticado; 403 = autenticado pero sin permiso.
