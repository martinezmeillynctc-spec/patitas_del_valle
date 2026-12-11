
# Rutas de la aplicación del catálogo.

from django.urls import path

from . import views


urlpatterns = [
    path(
        "productos/",
        views.listar_productos,
        name="listar_productos"
    ),
    path(
        "productos/<int:id>/",
        views.detalle_producto,
        name="detalle_producto"
    ),
]
