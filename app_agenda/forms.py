
from datetime import datetime, timedelta

from django import forms
from django.utils import timezone

from app_catalogo.models import Servicio
from app_usuarios.models import Mascota

from .models import Cita, Horario


# Formulario para reservar una cita.
class CitaForm(forms.ModelForm):

    class Meta:
        model = Cita
        fields = [
            "mascota",
            "servicio",
            "fecha",
            "hora_inicio",
            "observaciones",
        ]

        widgets = {
            "fecha": forms.DateInput(
                attrs={
                    "type": "date",
                }
            ),
            "hora_inicio": forms.TimeInput(
                attrs={
                    "type": "time",
                }
            ),
            "observaciones": forms.Textarea(
                attrs={
                    "rows": 4,
                }
            ),
        }

    def __init__(self, *args, usuario=None, **kwargs):
        super().__init__(*args, **kwargs)

        self.usuario = usuario
        self.hora_fin_calculada = None

        # Mostrar únicamente las mascotas del usuario.
        self.fields["mascota"].queryset = Mascota.objects.filter(
            propietario=usuario
        )

        # Mostrar únicamente los servicios activos.
        self.fields["servicio"].queryset = Servicio.objects.filter(
            activo=True
        )

    def clean(self):
        datos = super().clean()

        mascota = datos.get("mascota")
        servicio = datos.get("servicio")
        fecha = datos.get("fecha")
        hora_inicio = datos.get("hora_inicio")

        if not all([mascota, servicio, fecha, hora_inicio]):
            return datos

        # Verificar que la mascota pertenezca al usuario.
        if mascota.propietario != self.usuario:
            self.add_error(
                "mascota",
                "No puedes reservar citas para mascotas de otros usuarios."
            )

        # Verificar que el servicio esté activo.
        if not servicio.activo:
            self.add_error(
                "servicio",
                "El servicio seleccionado no está disponible."
            )
            return datos

        # Verificar que la fecha no esté en el pasado.
        if fecha <= timezone.localdate():
            self.add_error(
                "fecha",
                "Debes seleccionar una fecha futura."
            )
            return datos

        # Calcular la hora de finalización según la duración del servicio.
        inicio = datetime.combine(fecha, hora_inicio)

        fin = inicio + timedelta(
            minutes=servicio.duracion_minutos
        )

        if fin.date() != fecha:
            self.add_error(
                "hora_inicio",
                "La cita debe finalizar el mismo día."
            )
            return datos

        hora_fin = fin.time()
        self.hora_fin_calculada = hora_fin

        # Buscar el horario de atención del día seleccionado.
        dia_semana = fecha.weekday() + 1

        horario = Horario.objects.filter(
            dia=dia_semana,
            activo=True
        ).first()

        if horario is None:
            self.add_error(
                "fecha",
                "No hay atención disponible para el día seleccionado."
            )
            return datos

        # Comprobar que la cita esté dentro del horario de atención.
        if (
            hora_inicio < horario.hora_apertura
            or hora_fin > horario.hora_cierre
        ):
            self.add_error(
                "hora_inicio",
                "La cita debe estar dentro del horario de atención."
            )

        # Evitar que dos citas ocupen el mismo horario.
        citas_existentes = Cita.objects.filter(
            fecha=fecha,
            estado__in=["PENDIENTE", "CONFIRMADA"],
            hora_inicio__lt=hora_fin,
            hora_fin__gt=hora_inicio
        )

        if self.instance.pk:
            citas_existentes = citas_existentes.exclude(
                pk=self.instance.pk
            )

        if citas_existentes.exists():
            self.add_error(
                "hora_inicio",
                "Ese horario ya está ocupado. Selecciona otro."
            )

        return datos
