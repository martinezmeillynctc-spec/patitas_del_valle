
from django.urls import path

from . import views


urlpatterns = [
    path("carrito/", views.ver_carrito, name="ver_carrito"),

    path(
        "carrito/agregar/<int:id>/",
        views.agregar_al_carrito,
        name="agregar_al_carrito"
    ),

    path(
        "carrito/actualizar/<int:id>/",
        views.actualizar_carrito,
        name="actualizar_carrito"
    ),

    path(
        "carrito/quitar/<int:id>/",
        views.quitar_del_carrito,
        name="quitar_del_carrito"
    ),

    path(
        "carrito/quitar-cita/<int:id>/",
        views.quitar_cita_del_carrito,
        name="quitar_cita_del_carrito"
    ),

    path(
        "carrito/vaciar/",
        views.vaciar_carrito,
        name="vaciar_carrito"
    ),

    path(
        "finalizar/",
        views.finalizar_compra,
        name="finalizar_compra"
    ),

    path(
        "mis_pedidos/",
        views.listar_pedidos,
        name="listar_pedidos"
    ),

    path(
        "pedido/<int:id>/",
        views.detalle_pedido,
        name="detalle_pedido"
    ),
]
