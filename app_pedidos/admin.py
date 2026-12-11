
from django.contrib import admin

from .models import Pedido, DetallePedido


class DetallePedidoInline(admin.TabularInline):

    model = DetallePedido
    extra = 1

    readonly_fields = (
        'nombre_producto',
        'precio_unitario',
    )


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'cliente',
        'creado_en',
        'estado',
        'metodo_pago',
        'total',
    )

    list_filter = (
        'estado',
        'metodo_pago',
        'creado_en',
    )

    search_fields = (
        'cliente__username',
        'cliente__email',
    )

    readonly_fields = (
        'creado_en',
    )

    ordering = (
        '-creado_en',
    )

    inlines = (
        DetallePedidoInline,
    )


@admin.register(DetallePedido)
class DetallePedidoAdmin(admin.ModelAdmin):

    list_display = (
        'pedido',
        'producto',
        'nombre_producto',
        'precio_unitario',
        'cantidad',
    )

    search_fields = (
        'nombre_producto',
        'producto__nombre',
    )
