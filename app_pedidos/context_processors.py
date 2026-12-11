# Proporciona información del carrito a todas las plantillas.

from .carrito import cantidad_total


# Obtiene la cantidad total de unidades del carrito.
def datos_carrito(request):
    return {
        "carrito_cantidad": cantidad_total(request)
    }