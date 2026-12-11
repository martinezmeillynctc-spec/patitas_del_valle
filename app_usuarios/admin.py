from django.contrib import admin
from .models import Perfil, Mascota


@admin.register(Perfil)
class PerfilAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'telefono', 'direccion', 'rol')
    list_filter = ('rol',)
    search_fields = ('usuario__username', 'usuario__email', 'telefono')


@admin.register(Mascota)
class MascotaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'especie', 'raza', 'perfil')
    list_filter = ('especie', 'sexo')
    search_fields = ('nombre', 'raza', 'perfil__usuario__username')
