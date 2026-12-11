
from django.shortcuts import get_object_or_404, render

from .models import Producto


# Muestra los productos disponibles.
def listar_productos(request):
    productos = Producto.objects.filter(
        disponible=True
    ).select_related("categoria")

    return render(
        request,
        "app_catalogo/listar_productos.html",
        {"productos": productos}
    )


# Muestra el detalle de un producto.
def detalle_producto(request, id):
    producto = get_object_or_404(
        Producto,
        id=id,
        disponible=True
    )

    return render(
        request,
        "app_catalogo/detalle_producto.html",
        {"producto": producto}
    )
