
import pytest

from decimal import Decimal
from django.contrib.auth.models import User
from django.db.models.deletion import ProtectedError

from app_catalogo.models import Categoria, Producto
from .models import Pedido, DetallePedido


@pytest.mark.django_db
def test_crear_pedido():

    cliente = User.objects.create_user(
        username='cliente1',
        password='ClavePrueba123'
    )

    pedido = Pedido.objects.create(
        cliente=cliente,
        direccion_entrega='Calle 10 # 20-30',
        total=Decimal('85000.00')
    )

    assert pedido.cliente == cliente
    assert pedido.estado == 'PENDIENTE'
    assert pedido.total == Decimal('85000.00')


@pytest.mark.django_db
def test_pedido_tiene_valores_predeterminados():

    cliente = User.objects.create_user(
        username='cliente2',
        password='ClavePrueba123'
    )

    pedido = Pedido.objects.create(
        cliente=cliente,
        direccion_entrega='Carrera 5 # 10-20'
    )

    assert pedido.estado == 'PENDIENTE'
    assert pedido.metodo_pago == 'CONTRAENTREGA'
    assert pedido.total == Decimal('0')


@pytest.mark.django_db
def test_crear_detalle_de_pedido():

    cliente = User.objects.create_user(
        username='cliente3',
        password='ClavePrueba123'
    )

    categoria = Categoria.objects.create(
        nombre='Alimentación'
    )

    producto = Producto.objects.create(
        nombre='Alimento para perros',
        precio=Decimal('85000.00'),
        categoria=categoria
    )

    pedido = Pedido.objects.create(
        cliente=cliente,
        direccion_entrega='Calle 15 # 20-30'
    )

    detalle = DetallePedido.objects.create(
        pedido=pedido,
        producto=producto,
        nombre_producto=producto.nombre,
        precio_unitario=producto.precio,
        cantidad=2
    )

    assert detalle.pedido == pedido
    assert detalle.producto == producto
    assert detalle.nombre_producto == 'Alimento para perros'


@pytest.mark.django_db
def test_calcular_subtotal():

    cliente = User.objects.create_user(
        username='cliente4',
        password='ClavePrueba123'
    )

    categoria = Categoria.objects.create(
        nombre='Accesorios'
    )

    producto = Producto.objects.create(
        nombre='Collar',
        precio=Decimal('25000.00'),
        categoria=categoria
    )

    pedido = Pedido.objects.create(
        cliente=cliente,
        direccion_entrega='Calle 20 # 10-15'
    )

    detalle = DetallePedido.objects.create(
        pedido=pedido,
        producto=producto,
        nombre_producto=producto.nombre,
        precio_unitario=Decimal('25000.00'),
        cantidad=3
    )

    assert detalle.subtotal == Decimal('75000.00')


@pytest.mark.django_db
def test_no_se_puede_eliminar_producto_con_detalles():

    cliente = User.objects.create_user(
        username='cliente5',
        password='ClavePrueba123'
    )

    categoria = Categoria.objects.create(
        nombre='Higiene'
    )

    producto = Producto.objects.create(
        nombre='Champú',
        precio=Decimal('18000.00'),
        categoria=categoria
    )

    pedido = Pedido.objects.create(
        cliente=cliente,
        direccion_entrega='Calle 8 # 12-15'
    )

    DetallePedido.objects.create(
        pedido=pedido,
        producto=producto,
        nombre_producto=producto.nombre,
        precio_unitario=producto.precio,
        cantidad=1
    )

    with pytest.raises(ProtectedError):
        producto.delete()


@pytest.mark.django_db
def test_no_se_puede_eliminar_cliente_con_pedidos():

    cliente = User.objects.create_user(
        username='cliente6',
        password='ClavePrueba123'
    )

    Pedido.objects.create(
        cliente=cliente,
        direccion_entrega='Carrera 8 # 15-20'
    )

    with pytest.raises(ProtectedError):
        cliente.delete()


@pytest.mark.django_db
def test_pedido_se_ordena_del_mas_reciente_al_mas_antiguo():

    cliente = User.objects.create_user(
        username='cliente7',
        password='ClavePrueba123'
    )

    pedido_antiguo = Pedido.objects.create(
        cliente=cliente,
        direccion_entrega='Calle 1'
    )

    pedido_reciente = Pedido.objects.create(
        cliente=cliente,
        direccion_entrega='Calle 2'
    )

    pedidos = list(Pedido.objects.all())

    assert pedidos[0] == pedido_reciente
    assert pedidos[1] == pedido_antiguo


@pytest.mark.django_db
def test_pedido_muestra_su_numero_y_cliente():

    cliente = User.objects.create_user(
        username='cliente8',
        password='ClavePrueba123'
    )

    pedido = Pedido.objects.create(
        cliente=cliente,
        direccion_entrega='Calle 30'
    )

    assert str(pedido) == f'Pedido #{pedido.id} de cliente8'
