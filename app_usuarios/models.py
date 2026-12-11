from django.db import models
from django.contrib.auth.models import User


class Perfil(models.Model):

    ROLES = [
        ('cliente', 'Cliente'),
        ('administrador', 'Administrador'),
    ]

    usuario = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='perfil'
    )

    telefono = models.CharField(max_length=20)
    direccion = models.CharField(max_length=255)

    rol = models.CharField(
        max_length=20,
        choices=ROLES,
        default='cliente'
    )

    def __str__(self):
        return self.usuario.username


class Mascota(models.Model):

    ESPECIES = [
        ('perro', 'Perro'),
        ('gato', 'Gato'),
        ('otro', 'Otro'),
    ]

    SEXOS = [
        ('macho', 'Macho'),
        ('hembra', 'Hembra'),
    ]

    perfil = models.ForeignKey(
        Perfil,
        on_delete=models.CASCADE,
        related_name='mascotas'
    )

    nombre = models.CharField(max_length=100)
    especie = models.CharField(max_length=20, choices=ESPECIES)
    raza = models.CharField(max_length=100, blank=True)
    fecha_nacimiento = models.DateField(null=True, blank=True)
    sexo = models.CharField(
        max_length=10,
        choices=SEXOS,
        blank=True
    )
    observaciones = models.TextField(blank=True)
    imagen = models.ImageField(
        upload_to='mascotas/',
        null=True,
        blank=True
    )

    fecha_registro = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nombre
