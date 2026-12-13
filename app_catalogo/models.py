
from django.db import models
from django.db.models import Q
from django.core.validators import MinValueValidator


class Categoria(models.Model):

    nombre = models.CharField(
        max_length=60,
        unique=True,
        verbose_name="Nombre de la categoría"
    )

    descripcion = models.CharField(
        max_length=200,
        blank=True,
        verbose_name="Descripción"
    )

    class Meta:
        verbose_name = "categoría"
        verbose_name_plural = "categorías"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class Producto(models.Model):

    nombre = models.CharField(max_length=120)

    descripcion = models.TextField(
        blank=True,
        verbose_name="Descripción"
    )

    precio = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )

    stock = models.PositiveIntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        verbose_name="Unidades en inventario"
    )

    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT,
        related_name="productos",
        verbose_name="Categoría"
    )

    imagen = models.ImageField(
        upload_to="productos/",
        blank=True
    )

    disponible = models.BooleanField(default=True)

    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["nombre"]
        constraints = [
            models.CheckConstraint(
                condition=Q(precio__gte=0),
                name="producto_precio_no_negativo"
            ),
            models.CheckConstraint(
                condition=Q(stock__gte=0),
                name="producto_stock_no_negativo"
            )
        ]

    def __str__(self):
        return self.nombre


class Servicio(models.Model):

    TIPOS = [
        ("PELUQUERIA", "Peluquería"),
        ("VETERINARIA", "Veterinaria"),
        ("PASEO", "Paseo"),
    ]

    nombre = models.CharField(max_length=120)

    tipo = models.CharField(
        max_length=12,
        choices=TIPOS
    )

    descripcion = models.TextField(
        blank=True,
        verbose_name="Descripción"
    )

    precio = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )

    duracion_minutos = models.PositiveIntegerField(
        default=60,
        validators=[MinValueValidator(1)],
        verbose_name="Duración (minutos)"
    )

    imagen = models.ImageField(
        upload_to="servicios/",
        blank=True
    )

    activo = models.BooleanField(default=True)

    class Meta:
        ordering = ["tipo", "nombre"]
        constraints = [
            models.CheckConstraint(
                condition=Q(precio__gte=0),
                name="servicio_precio_no_negativo"
            ),
            models.CheckConstraint(
                condition=Q(duracion_minutos__gte=1),
                name="servicio_duracion_positiva"
            )
        ]

    def __str__(self):
        return f"{self.nombre} ({self.get_tipo_display()})"
