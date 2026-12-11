
from django.contrib import admin

from .models import Horario, Cita


# Configuración de los horarios en el administrador.
@admin.register(Horario)
class HorarioAdmin(admin.ModelAdmin):
    list_display = (
        "dia",
        "hora_apertura",
        "hora_cierre",
        "activo",
    )

    list_filter = ("dia", "activo")


# Configuración de las citas en el administrador.
@admin.register(Cita)
class CitaAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "cliente",
        "mascota",
        "servicio",
        "fecha",
        "hora_inicio",
        "hora_fin",
        "estado",
    )

    list_filter = ("estado", "fecha", "servicio")

    search_fields = (
        "cliente__username",
        "mascota__nombre",
        "servicio__nombre",
    )

    readonly_fields = ("creada_en",)
