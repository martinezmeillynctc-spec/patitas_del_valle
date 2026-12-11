
from django.urls import path

from . import views


urlpatterns = [
    path(
        "",
        views.listar_citas,
        name="listar_citas"
    ),

    path(
        "reservar",
        views.reservar_cita,
        name="reservar_cita"
    ),

    path(
        "cancelar/<int:id>",
        views.cancelar_cita,
        name="cancelar_cita"
    ),
]
