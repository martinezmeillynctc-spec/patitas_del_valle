
from django.contrib import admin

from .models import Perfil, Mascota


@admin.register(Perfil)
class PerfilAdmin(admin.ModelAdmin):

    list_display = (
        'usuario',
        'telefono',
        'direccion',
        'barrio',
    )

    search_fields = (
        'usuario__username',
        'usuario__email',
        'telefono',
    )


@admin.register(Mascota)
class MascotaAdmin(admin.ModelAdmin):

    list_display = (
        'nombre',
        'especie',
        'raza',
        'edad_anios',
        'sexo',
        'propietario',
        'fecha_registro',
    )

    list_filter = (
        'especie',
        'sexo',
    )

    search_fields = (
        'nombre',
        'raza',
        'propietario__username',
    )

    readonly_fields = (
        'fecha_registro',
    )

    ordering = (
        'nombre',
    )
