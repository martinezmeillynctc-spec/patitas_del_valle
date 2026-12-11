
from django.conf import settings
from django.db import models

from app_catalogo.models import Servicio
from app_usuarios.models import Mascota


# Almacena los horarios de atención.
class Horario(models.Model):

    DIAS_SEMANA = [
        (1, "Lunes"),
        (2, "Martes"),
        (3, "Miércoles"),
        (4, "Jueves"),
        (5, "Viernes"),
        (6, "Sábado"),
        (7, "Domingo"),
    ]

    dia = models.PositiveSmallIntegerField(
        choices=DIAS_SEMANA,
        unique=True
    )

    hora_apertura = models.TimeField()
    hora_cierre = models.TimeField()
    activo = models.BooleanField(default=True)

    class Meta:
        ordering = ["dia"]
        verbose_name = "Horario"
        verbose_name_plural = "Horarios"

    def __str__(self):
        return f"{self.get_dia_display()}: {self.hora_apertura} - {self.hora_cierre}"


# Almacena las citas solicitadas por los clientes.
class Cita(models.Model):

    ESTADOS = [
        ("PENDIENTE", "Pendiente"),
        ("CONFIRMADA", "Confirmada"),
        ("CANCELADA", "Cancelada"),
        ("COMPLETADA", "Completada"),
    ]

    cliente = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="citas"
    )

    mascota = models.ForeignKey(
        Mascota,
        on_delete=models.PROTECT,
        related_name="citas"
    )

    servicio = models.ForeignKey(
        Servicio,
        on_delete=models.PROTECT,
        related_name="citas"
    )

    fecha = models.DateField()
    hora_inicio = models.TimeField()
    hora_fin = models.TimeField()

    estado = models.CharField(
        max_length=10,
        choices=ESTADOS,
        default="PENDIENTE"
    )

    observaciones = models.TextField(blank=True)
    creada_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["fecha", "hora_inicio"]
        verbose_name = "Cita"
        verbose_name_plural = "Citas"

    def __str__(self):
        return f"Cita #{self.id} - {self.mascota.nombre} - {self.fecha}"