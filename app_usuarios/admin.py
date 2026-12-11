
from django.contrib import admin
from .models import Perfil, Mascota


@admin.register(Perfil)
class PerfilAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'telefono', 'direccion', 'barrio')
    search_fields = ('usuario__username', 'usuario__email', 'telefono')


@admin.register(Mascota)
class MascotaAdmin(admin.ModelAdmin):
    list_display = (
        'nombre',
        'especie',
        'raza',
        'edad_anios',
        'propietario'
    )

    list_filter = ('especie', 'sexo')

    search_fields = (
        'nombre',
        'raza',
        'propietario__username'
    )
