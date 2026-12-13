
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from app_catalogo.models import Producto
from app_usuarios.models import Perfil
from app_agenda.models import Cita

from . import carrito
from .forms import PedidoForm
from .models import Pedido, DetallePedido


# =========================================================
# 1. MOSTRAR EL CARRITO
# =========================================================

def ver_carrito(request):
    items, total = carrito.detallar(request)

    return render(request, "app_pedidos/carrito.html", {
        "items": items,
        "total": total,
    })


# =========================================================
# 2. AGREGAR PRODUCTOS
# =========================================================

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
        messages.error(
            request,
            "La cantidad debe ser mayor que cero."
        )
        return redirect("detalle_producto", id=producto.id)

    cantidad_actual = carrito.cantidad_de(
        request,
        producto.id
    )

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


# =========================================================
# 3. ACTUALIZAR PRODUCTOS
# =========================================================

@require_POST
def actualizar_carrito(request, id):
    producto = get_object_or_404(
        Producto,
        id=id
    )

    cantidad = carrito.entero(
        request.POST.get("cantidad"),
        defecto=0
    )

    if cantidad <= 0:
        carrito.quitar(request, producto.id)

        messages.success(
            request,
            "Producto retirado del carrito."
        )

        return redirect("ver_carrito")

    if cantidad > producto.stock:
        messages.error(
            request,
            "La cantidad supera las unidades disponibles."
        )
        return redirect("ver_carrito")

    carrito.fijar(
        request,
        producto.id,
        cantidad
    )

    messages.success(
        request,
        "Cantidad actualizada correctamente."
    )

    return redirect("ver_carrito")


# =========================================================
# 4. RETIRAR PRODUCTOS
# =========================================================

@require_POST
def quitar_del_carrito(request, id):
    carrito.quitar(request, id)

    messages.success(
        request,
        "Producto retirado del carrito."
    )

    return redirect("ver_carrito")


# =========================================================
# 5. RETIRAR RESERVAS
# =========================================================

@login_required
@require_POST
def quitar_cita_del_carrito(request, id):
    cita = get_object_or_404(
        Cita,
        id=id,
        cliente=request.user
    )

    carrito.quitar_cita(
        request,
        cita.id
    )

    messages.success(
        request,
        "La reserva fue retirada del carrito."
    )

    return redirect("ver_carrito")


# =========================================================
# 6. VACIAR EL CARRITO
# =========================================================

@require_POST
def vaciar_carrito(request):
    carrito.vaciar(request)

    messages.success(
        request,
        "El carrito está vacío."
    )

    return redirect("ver_carrito")


# =========================================================
# 7. FINALIZAR COMPRA O CONFIRMAR RESERVAS
# =========================================================

@login_required
def finalizar_compra(request):

    carrito_actual = carrito.leer(request)

    if not carrito_actual:
        messages.warning(
            request,
            "Tu carrito está vacío."
        )
        return redirect("ver_carrito")

    # -----------------------------------------------------
    # SEPARAR PRODUCTOS Y RESERVAS
    # -----------------------------------------------------

    ids_productos = []
    ids_citas = []

    cantidades_productos = {}

    try:
        for clave, cantidad in carrito_actual.items():

            clave = str(clave)

            if clave.startswith(carrito.PREFIJO_CITA):

                id_cita = int(
                    clave[len(carrito.PREFIJO_CITA):]
                )

                if id_cita <= 0:
                    raise ValueError(
                        "Hay una reserva inválida en el carrito."
                    )

                ids_citas.append(id_cita)

            else:

                id_producto = int(clave)
                cantidad = carrito.entero(cantidad, defecto=0)

                if id_producto <= 0 or cantidad <= 0:
                    raise ValueError(
                        "Hay un producto o una cantidad inválida en el carrito."
                    )

                ids_productos.append(id_producto)
                cantidades_productos[id_producto] = cantidad

    except (TypeError, ValueError):
        messages.error(
            request,
            "No se pudo procesar el contenido del carrito."
        )
        return redirect("ver_carrito")

    # La dirección solamente es obligatoria
    # cuando hay productos para entregar.
    requiere_direccion = bool(ids_productos)

    # -----------------------------------------------------
    # DATOS DEL PERFIL
    # -----------------------------------------------------

    perfil = Perfil.objects.filter(
        usuario=request.user
    ).first()

    direccion_inicial = (
        perfil.direccion if perfil else ""
    )

    # -----------------------------------------------------
    # FORMULARIO
    # -----------------------------------------------------

    if request.method == "POST":

        formulario = PedidoForm(
            request.POST,
            requiere_direccion=requiere_direccion
        )

        if formulario.is_valid():

            try:

                with transaction.atomic():

                    total = Decimal("0")
                    detalles = []

                    # =====================================
                    # VALIDAR PRODUCTOS
                    # =====================================

                    productos = Producto.objects.select_for_update().filter(
                        id__in=ids_productos,
                        disponible=True
                    )

                    productos_por_id = {
                        producto.id: producto
                        for producto in productos
                    }

                    if len(productos_por_id) != len(ids_productos):
                        raise ValueError(
                            "Uno o más productos ya no están disponibles."
                        )

                    for producto_id in ids_productos:

                        producto = productos_por_id[producto_id]

                        cantidad = cantidades_productos[producto_id]

                        if cantidad > producto.stock:
                            raise ValueError(
                                f"No hay suficientes unidades de {producto.nombre}."
                            )

                        subtotal = producto.precio * cantidad

                        total += subtotal

                        detalles.append({
                            "tipo": "producto",
                            "producto": producto,
                            "cita": None,
                            "cantidad": cantidad,
                            "precio": producto.precio,
                        })

                    # =====================================
                    # VALIDAR RESERVAS
                    # =====================================

                    citas = Cita.objects.select_for_update().select_related(
                        "servicio",
                        "mascota"
                    ).filter(
                        id__in=ids_citas,
                        cliente=request.user
                    )

                    citas_por_id = {
                        cita.id: cita
                        for cita in citas
                    }

                    if len(citas_por_id) != len(ids_citas):
                        raise ValueError(
                            "Una o más reservas no existen o no te pertenecen."
                        )

                    for cita_id in ids_citas:

                        cita = citas_por_id[cita_id]

                        if cita.estado not in ["PENDIENTE", "CONFIRMADA"]:
                            raise ValueError(
                                f"La reserva de {cita.mascota.nombre} "
                                "ya no se puede procesar."
                            )

                        # Evitar que una misma cita
                        # se agregue a varios pedidos.
                        ya_procesada = DetallePedido.objects.filter(
                            cita_id=cita.id
                        ).exists()

                        if ya_procesada:
                            raise ValueError(
                                "Una de las reservas ya está asociada a un pedido."
                            )

                        precio = Decimal(
                            str(cita.servicio.precio)
                        )

                        total += precio

                        detalles.append({
                            "tipo": "reserva",
                            "producto": None,
                            "cita": cita,
                            "cantidad": 1,
                            "precio": precio,
                        })

                    # =====================================
                    # CREAR PEDIDO
                    # =====================================

                    pedido = formulario.save(commit=False)

                    pedido.cliente = request.user
                    pedido.total = total

                    pedido.save()

                    # =====================================
                    # CREAR DETALLES DEL PEDIDO
                    # =====================================

                    for item in detalles:

                        if item["tipo"] == "producto":

                            producto = item["producto"]

                            DetallePedido.objects.create(
                                pedido=pedido,
                                producto=producto,
                                cita=None,
                                nombre_producto=producto.nombre,
                                precio_unitario=item["precio"],
                                cantidad=item["cantidad"]
                            )

                            # Descontar existencias
                            # únicamente de productos.
                            producto.stock -= item["cantidad"]

                            producto.save(
                                update_fields=["stock"]
                            )

                        else:

                            cita = item["cita"]

                            DetallePedido.objects.create(
                                pedido=pedido,
                                producto=None,
                                cita=cita,
                                nombre_producto=(
                                    f"{cita.servicio.nombre} "
                                    f"para {cita.mascota.nombre}"
                                ),
                                precio_unitario=item["precio"],
                                cantidad=1
                            )

                # Vaciar el carrito solamente
                # después de crear correctamente el pedido.
                carrito.vaciar(request)

                messages.success(
                    request,
                    "¡Tu pedido y tus reservas se procesaron correctamente!"
                )

                return redirect(
                    "detalle_pedido",
                    id=pedido.id
                )

            except ValueError as error:

                messages.error(
                    request,
                    str(error)
                )

                return redirect("ver_carrito")

    else:

        formulario = PedidoForm(
            initial={
                "direccion_entrega": direccion_inicial
            },
            requiere_direccion=requiere_direccion
        )

    # -----------------------------------------------------
    # MOSTRAR RESUMEN
    # -----------------------------------------------------

    items, total = carrito.detallar(request)

    return render(
        request,
        "app_pedidos/finalizar_compra.html",
        {
            "formulario": formulario,
            "items": items,
            "total": total,
        }
    )


# =========================================================
# 8. LISTAR PEDIDOS
# =========================================================

@login_required
def listar_pedidos(request):

    pedidos = Pedido.objects.filter(
        cliente=request.user
    ).prefetch_related("detalles")

    return render(
        request,
        "app_pedidos/listar_pedidos.html",
        {
            "pedidos": pedidos,
        }
    )


# =========================================================
# 9. DETALLE DE UN PEDIDO
# =========================================================

@login_required
def detalle_pedido(request, id):

    pedido = get_object_or_404(
        Pedido.objects.prefetch_related("detalles"),
        id=id,
        cliente=request.user
    )

    return render(
        request,
        "app_pedidos/detalle_pedido.html",
        {
            "pedido": pedido,
        }
    )
