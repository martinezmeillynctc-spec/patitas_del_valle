
# Vistas para administrar el carrito de compras.

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from app_catalogo.models import Producto

from . import carrito


# Muestra los productos agregados al carrito.
def ver_carrito(request):
    items, total = carrito.detallar(request)

    return render(request, "app_pedidos/carrito.html", {
        "items": items,
        "total": total,
    })


# Agrega un producto al carrito.
@require_POST
def agregar_al_carrito(request, id):
    producto = get_object_or_404(
        Producto,
        id=id,
        disponible=True
    )

    cantidad = carrito.entero(
        request.POST.get("cantidad"),
        defecto=1
    )

    if cantidad < 1:
        messages.error(request, "La cantidad debe ser mayor que cero.")
        return redirect("detalle_producto", id=producto.id)

    cantidad_actual = carrito.cantidad_de(request, producto.id)

    if cantidad_actual + cantidad > producto.stock:
        messages.error(
            request,
            "No hay suficientes unidades disponibles."
        )
        return redirect("detalle_producto", id=producto.id)

    carrito.agregar(request, producto.id, cantidad)

    messages.success(
        request,
        "Producto agregado al carrito correctamente."
    )

    return redirect("ver_carrito")


# Actualiza la cantidad de un producto del carrito.
@require_POST
def actualizar_carrito(request, id):
    producto = get_object_or_404(Producto, id=id)

    cantidad = carrito.entero(
        request.POST.get("cantidad"),
        defecto=0
    )

    if cantidad <= 0:
        carrito.quitar(request, producto.id)
        messages.success(request, "Producto retirado del carrito.")
        return redirect("ver_carrito")

    if cantidad > producto.stock:
        messages.error(
            request,
            "La cantidad supera las unidades disponibles."
        )
        return redirect("ver_carrito")

    carrito.fijar(request, producto.id, cantidad)

    messages.success(request, "Cantidad actualizada correctamente.")

    return redirect("ver_carrito")


# Retira un producto del carrito.
@require_POST
def quitar_del_carrito(request, id):
    carrito.quitar(request, id)

    messages.success(request, "Producto retirado del carrito.")

    return redirect("ver_carrito")


# Vacía todos los productos del carrito.
@require_POST
def vaciar_carrito(request):
    carrito.vaciar(request)

    messages.success(request, "El carrito está vacío.")

    return redirect("ver_carrito")
