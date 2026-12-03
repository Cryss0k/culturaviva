"""Rutas de la API REST de espectáculos (DUEÑO: Cristian). Montadas en /api/."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register('espectaculos', views.EspectaculoViewSet, basename='espectaculo')

urlpatterns = [
    path('demo/', views.demo, name='api_demo'),   # antes del router
    path('', include(router.urls)),
]
