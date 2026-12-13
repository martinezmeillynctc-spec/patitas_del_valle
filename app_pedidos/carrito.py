
# Funciones para administrar el carrito mediante sesiones.

from decimal import Decimal

from app_catalogo.models import Producto
from app_agenda.models import Cita


CLAVE_SESION = "carrito"
PREFIJO_CITA = "cita_"


# =========================================================
# 1. ADMINISTRACIÓN GENERAL
# =========================================================

def leer(request):
    return request.session.get(CLAVE_SESION, {})


def guardar(request, carrito):
    request.session[CLAVE_SESION] = carrito
    request.session.modified = True


# =========================================================
# 2. PRODUCTOS
# =========================================================

def cantidad_de(request, producto_id):
    return leer(request).get(str(producto_id), 0)


def agregar(request, producto_id, cantidad=1):
    carrito = leer(request)
    clave = str(producto_id)

    carrito[clave] = carrito.get(clave, 0) + cantidad

    guardar(request, carrito)


def fijar(request, producto_id, cantidad):
    carrito = leer(request)
    clave = str(producto_id)

    if cantidad <= 0:
        carrito.pop(clave, None)
    else:
        carrito[clave] = cantidad

    guardar(request, carrito)


def quitar(request, producto_id):
    fijar(request, producto_id, 0)


# =========================================================
# 3. RESERVAS
# =========================================================

def agregar_cita(request, cita_id):
    """
    Agrega una reserva al carrito.
    Una misma reserva no puede agregarse dos veces.
    """
    carrito = leer(request)
    clave = f"{PREFIJO_CITA}{cita_id}"

    carrito[clave] = 1

    guardar(request, carrito)


def quitar_cita(request, cita_id):
    """Retira una reserva específica del carrito."""
    carrito = leer(request)
    clave = f"{PREFIJO_CITA}{cita_id}"

    carrito.pop(clave, None)

    guardar(request, carrito)


# =========================================================
# 4. VACIAR Y CONTAR
# =========================================================

def vaciar(request):
    guardar(request, {})


def cantidad_total(request):
    return sum(
        cantidad
        for cantidad in leer(request).values()
        if isinstance(cantidad, int) and cantidad > 0
    )


# =========================================================
# 5. DETALLAR PRODUCTOS Y RESERVAS
# =========================================================

def detallar(request):
    carrito = leer(request)

    items = []
    total = Decimal("0")

    ids_productos = []
    ids_citas = []

    # Separamos los identificadores de cada tipo.
    for clave in carrito:

        if clave.startswith(PREFIJO_CITA):
            try:
                ids_citas.append(int(clave[len(PREFIJO_CITA):]))
            except ValueError:
                continue
        else:
            try:
                ids_productos.append(int(clave))
            except (TypeError, ValueError):
                continue

    # -----------------------------------------------------
    # PRODUCTOS
    # -----------------------------------------------------

    productos = Producto.objects.filter(id__in=ids_productos)

    for producto in productos:
        cantidad = carrito.get(str(producto.id), 0)

        if not isinstance(cantidad, int) or cantidad <= 0:
            continue

        subtotal = producto.precio * cantidad

        items.append({
            "tipo": "producto",
            "producto": producto,
            "cita": None,
            "cantidad": cantidad,
            "precio_unitario": producto.precio,
            "subtotal": subtotal,
        })

        total += subtotal

    # -----------------------------------------------------
    # RESERVAS
    # -----------------------------------------------------

    citas = Cita.objects.select_related(
        "servicio",
        "mascota",
        "cliente"
    ).filter(id__in=ids_citas)

    for cita in citas:

        # Una reserva siempre representa una sola unidad.
        precio = Decimal(str(cita.servicio.precio))

        items.append({
            "tipo": "reserva",
            "producto": None,
            "cita": cita,
            "cantidad": 1,
            "precio_unitario": precio,
            "subtotal": precio,
        })

        total += precio

    return items, total


# =========================================================
# 6. CONVERSIÓN SEGURA A ENTERO
# =========================================================

def entero(valor, defecto=1):
    try:
        return int(valor)
    except (TypeError, ValueError):
        return defecto
