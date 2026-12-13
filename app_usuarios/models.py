
from django.conf import settings
from django.db import models
from django.db.models import Q
from django.core.validators import MinValueValidator, MaxValueValidator


class Perfil(models.Model):

    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='perfil'
    )

    telefono = models.CharField(
        max_length=15,
        blank=True,
        verbose_name='Teléfono'
    )

    direccion = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='Dirección'
    )

    barrio = models.CharField(
        max_length=80,
        blank=True
    )

    def __str__(self):
        return f'Perfil de {self.usuario.username}'


class Mascota(models.Model):

    ESPECIES = [
        ('PERRO', 'Perro'),
        ('GATO', 'Gato'),
        ('OTRA', 'Otra'),
    ]

    SEXOS = [
        ('MACHO', 'Macho'),
        ('HEMBRA', 'Hembra'),
    ]

    propietario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='mascotas'
    )

    nombre = models.CharField(max_length=60)

    especie = models.CharField(
        max_length=5,
        choices=ESPECIES,
        default='PERRO'
    )

    raza = models.CharField(max_length=60, blank=True)

    edad_anios = models.PositiveSmallIntegerField(
        default=1,
        validators=[
            MinValueValidator(0),
            MaxValueValidator(50)
        ],
        verbose_name='Edad (años)'
    )

    sexo = models.CharField(
        max_length=10,
        choices=SEXOS,
        blank=True
    )

    observaciones = models.TextField(blank=True)

    imagen = models.ImageField(
        upload_to='mascotas/',
        blank=True
    )

    fecha_registro = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(edad_anios__gte=0) & Q(edad_anios__lte=50),
                name='mascota_edad_entre_0_y_50'
            )
        ]

    def __str__(self):
        return f'{self.nombre} ({self.get_especie_display()})'
