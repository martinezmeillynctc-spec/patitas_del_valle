
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from app_catalogo.models import Producto
from app_usuarios.models import Perfil

from . import carrito
from .forms import PedidoForm
from .models import Pedido, DetallePedido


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


# Permite confirmar la compra y crear el pedido.
@login_required
def finalizar_compra(request):
    carrito_actual = carrito.leer(request)

    if not carrito_actual:
        messages.warning(request, "Tu carrito está vacío.")
        return redirect("ver_carrito")

    perfil = Perfil.objects.filter(usuario=request.user).first()

    direccion_inicial = perfil.direccion if perfil else ""

    if request.method == "POST":
        formulario = PedidoForm(request.POST)

        if formulario.is_valid():
            try:
                with transaction.atomic():

                    ids = [int(clave) for clave in carrito_actual]

                    productos = Producto.objects.select_for_update().filter(
                        id__in=ids,
                        disponible=True
                    )

                    productos_por_id = {
                        producto.id: producto
                        for producto in productos
                    }

                    if len(productos_por_id) != len(ids):
                        raise ValueError(
                            "Uno o más productos ya no están disponibles."
                        )

                    total = Decimal("0")
                    detalles = []

                    for clave, cantidad in carrito_actual.items():
                        producto = productos_por_id[int(clave)]

                        if cantidad < 1 or cantidad > producto.stock:
                            raise ValueError(
                                f"No hay suficientes unidades de {producto.nombre}."
                            )

                        subtotal = producto.precio * cantidad
                        total += subtotal

                        detalles.append({
                            "producto": producto,
                            "cantidad": cantidad,
                            "subtotal": subtotal,
                        })

                    pedido = formulario.save(commit=False)
                    pedido.cliente = request.user
                    pedido.total = total
                    pedido.save()

                    for item in detalles:
                        producto = item["producto"]

                        DetallePedido.objects.create(
                            pedido=pedido,
                            producto=producto,
                            nombre_producto=producto.nombre,
                            precio_unitario=producto.precio,
                            cantidad=item["cantidad"]
                        )

                        producto.stock -= item["cantidad"]
                        producto.save(update_fields=["stock"])

                carrito.vaciar(request)

                messages.success(
                    request,
                    "¡Tu compra se realizó correctamente!"
                )

                return redirect(
                    "detalle_pedido",
                    id=pedido.id
                )

            except ValueError as error:
                messages.error(request, str(error))
                return redirect("ver_carrito")

    else:
        formulario = PedidoForm(
            initial={
                "direccion_entrega": direccion_inicial
            }
        )

    items, total = carrito.detallar(request)

    return render(request, "app_pedidos/finalizar_compra.html", {
        "formulario": formulario,
        "items": items,
        "total": total,
    })


# Muestra los pedidos del usuario autenticado.
@login_required
def listar_pedidos(request):
    pedidos = Pedido.objects.filter(
        cliente=request.user
    ).prefetch_related("detalles")

    return render(request, "app_pedidos/listar_pedidos.html", {
        "pedidos": pedidos,
    })


# Muestra el detalle de un pedido propio.
@login_required
def detalle_pedido(request, id):
    pedido = get_object_or_404(
        Pedido.objects.prefetch_related("detalles"),
        id=id,
        cliente=request.user
    )

    return render(request, "app_pedidos/detalle_pedido.html", {
        "pedido": pedido,
    })
