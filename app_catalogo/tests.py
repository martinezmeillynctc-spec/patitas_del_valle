
import pytest

from decimal import Decimal
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError

from .models import Categoria, Producto, Servicio


@pytest.mark.django_db
def test_crear_categoria():

    categoria = Categoria.objects.create(
        nombre='Alimentación',
        descripcion='Alimentos para mascotas'
    )

    assert categoria.nombre == 'Alimentación'
    assert str(categoria) == 'Alimentación'


@pytest.mark.django_db
def test_crear_producto_asociado_a_categoria():

    categoria = Categoria.objects.create(
        nombre='Accesorios'
    )

    producto = Producto.objects.create(
        nombre='Collar para mascotas',
        descripcion='Collar ajustable',
        precio=Decimal('25000.00'),
        stock=15,
        categoria=categoria
    )

    assert producto.categoria == categoria
    assert producto.nombre == 'Collar para mascotas'
    assert producto.precio == Decimal('25000.00')


@pytest.mark.django_db
def test_producto_tiene_valores_predeterminados():

    categoria = Categoria.objects.create(
        nombre='Higiene'
    )

    producto = Producto.objects.create(
        nombre='Champú para mascotas',
        precio=Decimal('18000.00'),
        categoria=categoria
    )

    assert producto.stock == 0
    assert producto.disponible is True
    assert producto.descripcion == ''


@pytest.mark.django_db
def test_no_se_puede_eliminar_categoria_con_productos():

    categoria = Categoria.objects.create(
        nombre='Alimentación'
    )

    Producto.objects.create(
        nombre='Alimento para perros',
        precio=Decimal('85000.00'),
        categoria=categoria
    )

    with pytest.raises(ProtectedError):
        categoria.delete()


@pytest.mark.django_db
def test_crear_servicio():

    servicio = Servicio.objects.create(
        nombre='Baño para mascotas',
        tipo='PELUQUERIA',
        descripcion='Servicio de baño',
        precio=Decimal('45000.00'),
        duracion_minutos=60
    )

    assert servicio.nombre == 'Baño para mascotas'
    assert servicio.tipo == 'PELUQUERIA'
    assert servicio.precio == Decimal('45000.00')
    assert servicio.activo is True


@pytest.mark.django_db
def test_servicio_muestra_tipo_legible():

    servicio = Servicio.objects.create(
        nombre='Paseo de mascotas',
        tipo='PASEO',
        precio=Decimal('20000.00')
    )

    assert servicio.get_tipo_display() == 'Paseo'
    assert str(servicio) == 'Paseo de mascotas (Paseo)'


@pytest.mark.django_db
def test_productos_se_ordenan_por_nombre():

    categoria = Categoria.objects.create(
        nombre='Accesorios'
    )

    Producto.objects.create(
        nombre='Collar',
        precio=Decimal('25000.00'),
        categoria=categoria
    )

    Producto.objects.create(
        nombre='Arnés',
        precio=Decimal('35000.00'),
        categoria=categoria
    )

    productos = list(Producto.objects.values_list('nombre', flat=True))

    assert productos == ['Arnés', 'Collar']


@pytest.mark.django_db
def test_servicios_se_ordenan_por_tipo_y_nombre():

    Servicio.objects.create(
        nombre='Paseo de mascotas',
        tipo='PASEO',
        precio=Decimal('20000.00')
    )

    Servicio.objects.create(
        nombre='Baño para mascotas',
        tipo='PELUQUERIA',
        precio=Decimal('45000.00')
    )

    servicios = list(
        Servicio.objects.values_list('nombre', flat=True)
    )

    assert servicios == [
        'Paseo de mascotas',
        'Baño para mascotas'
    ]


# PRUEBAS DE VALIDACIÓN DE VALORES NUMÉRICOS


@pytest.mark.django_db
def test_producto_no_acepta_precio_negativo():

    categoria = Categoria.objects.create(nombre='Accesorios')

    producto = Producto(
        nombre='Collar',
        precio=Decimal('-100.00'),
        categoria=categoria
    )

    with pytest.raises(ValidationError):
        producto.full_clean()


@pytest.mark.django_db
def test_producto_acepta_precio_cero():

    categoria = Categoria.objects.create(nombre='Accesorios')

    producto = Producto(
        nombre='Collar',
        precio=Decimal('0.00'),
        categoria=categoria
    )

    producto.full_clean()


@pytest.mark.django_db
def test_producto_no_acepta_stock_negativo():

    categoria = Categoria.objects.create(nombre='Accesorios')

    producto = Producto(
        nombre='Collar',
        precio=Decimal('10000.00'),
        stock=-1,
        categoria=categoria
    )

    with pytest.raises(ValidationError):
        producto.full_clean()


@pytest.mark.django_db
def test_base_datos_no_acepta_stock_negativo():

    categoria = Categoria.objects.create(nombre='Accesorios')

    with pytest.raises(IntegrityError):
        with transaction.atomic():
            Producto.objects.create(
                nombre='Collar',
                precio=Decimal('10000.00'),
                stock=-1,
                categoria=categoria
            )


@pytest.mark.django_db
def test_servicio_no_acepta_precio_negativo():

    servicio = Servicio(
        nombre='Baño para mascotas',
        tipo='PELUQUERIA',
        precio=Decimal('-100.00')
    )

    with pytest.raises(ValidationError):
        servicio.full_clean()


@pytest.mark.django_db
def test_servicio_acepta_precio_cero():

    servicio = Servicio(
        nombre='Baño para mascotas',
        tipo='PELUQUERIA',
        precio=Decimal('0.00')
    )

    servicio.full_clean()


@pytest.mark.django_db
def test_servicio_no_acepta_duracion_cero():

    servicio = Servicio(
        nombre='Baño para mascotas',
        tipo='PELUQUERIA',
        precio=Decimal('45000.00'),
        duracion_minutos=0
    )

    with pytest.raises(ValidationError):
        servicio.full_clean()


@pytest.mark.django_db
def test_base_datos_no_acepta_duracion_cero():

    with pytest.raises(IntegrityError):
        with transaction.atomic():
            Servicio.objects.create(
                nombre='Baño para mascotas',
                tipo='PELUQUERIA',
                precio=Decimal('45000.00'),
                duracion_minutos=0
            )
