
# Funciones para administrar el carrito de compras mediante sesiones.

from decimal import Decimal

from app_catalogo.models import Producto


CLAVE_SESION = "carrito"


# Obtiene el carrito guardado en la sesión.
def leer(request):
    return request.session.get(CLAVE_SESION, {})


# Guarda el carrito y notifica a Django que la sesión cambió.
def guardar(request, carrito):
    request.session[CLAVE_SESION] = carrito
    request.session.modified = True


# Consulta cuántas unidades de un producto hay en el carrito.
def cantidad_de(request, producto_id):
    return leer(request).get(str(producto_id), 0)


# Agrega unidades a un producto existente o nuevo.
def agregar(request, producto_id, cantidad=1):
    carrito = leer(request)
    clave = str(producto_id)

    carrito[clave] = carrito.get(clave, 0) + cantidad

    guardar(request, carrito)


# Establece una cantidad exacta; cero elimina el producto.
def fijar(request, producto_id, cantidad):
    carrito = leer(request)
    clave = str(producto_id)

    if cantidad <= 0:
        carrito.pop(clave, None)
    else:
        carrito[clave] = cantidad

    guardar(request, carrito)


# Retira un producto del carrito.
def quitar(request, producto_id):
    fijar(request, producto_id, 0)


# Elimina todos los productos del carrito.
def vaciar(request):
    guardar(request, {})


# Suma las unidades de todos los productos.
def cantidad_total(request):
    return sum(leer(request).values())


# Consulta los productos reales y calcula sus subtotales.
def detallar(request):
    carrito = leer(request)

    ids = [int(clave) for clave in carrito]
    productos = Producto.objects.filter(id__in=ids)

    items = []
    total = Decimal("0")

    for producto in productos:
        cantidad = carrito[str(producto.id)]
        subtotal = producto.precio * cantidad

        items.append({
            "producto": producto,
            "cantidad": cantidad,
            "subtotal": subtotal,
        })

        total += subtotal

    return items, total


# Convierte un valor a entero o devuelve un valor predeterminado.
def entero(valor, defecto=1):
    try:
        return int(valor)
    except (TypeError, ValueError):
        return defecto
