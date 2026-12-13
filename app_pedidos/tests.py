import pytest

from decimal import Decimal
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError

from app_catalogo.models import Categoria, Producto
from .models import Pedido, DetallePedido
from django.urls import reverse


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


# Crea un producto para las pruebas del carrito.
@pytest.fixture
def producto_carrito(db):
    categoria = Categoria.objects.create(
        nombre="Productos para carrito"
    )

    return Producto.objects.create(
        nombre="Producto de prueba",
        descripcion="Producto para probar el carrito",
        precio=Decimal("10000.00"),
        stock=10,
        categoria=categoria,
        disponible=True
    )


# Guarda un producto y su cantidad directamente en la sesión.
def guardar_producto_en_carrito(client, producto_id, cantidad):
    session = client.session
    session["carrito"] = {
        str(producto_id): cantidad
    }
    session.save()


# Comprueba que se muestra la página del carrito.
@pytest.mark.django_db
def test_ver_carrito(client):
    respuesta = client.get(reverse("ver_carrito"))

    assert respuesta.status_code == 200
    assert "app_pedidos/carrito.html" in [
        plantilla.name for plantilla in respuesta.templates
    ]


# Comprueba que se puede agregar un producto al carrito.
@pytest.mark.django_db
def test_agregar_producto_al_carrito(client, producto_carrito):
    respuesta = client.post(
        reverse("agregar_al_carrito", args=[producto_carrito.id]),
        {"cantidad": 2}
    )

    assert respuesta.status_code == 302

    session = client.session

    assert session["carrito"][str(producto_carrito.id)] == 2


# Comprueba que no se pueden agregar cantidades mayores al inventario.
@pytest.mark.django_db
def test_no_agregar_producto_superando_stock(client, producto_carrito):
    respuesta = client.post(
        reverse("agregar_al_carrito", args=[producto_carrito.id]),
        {"cantidad": 11}
    )

    assert respuesta.status_code == 302

    session = client.session

    assert str(producto_carrito.id) not in session.get("carrito", {})


# Comprueba que una cantidad igual a cero no se agrega.
@pytest.mark.django_db
def test_no_agregar_cantidad_cero(client, producto_carrito):
    respuesta = client.post(
        reverse("agregar_al_carrito", args=[producto_carrito.id]),
        {"cantidad": 0}
    )

    assert respuesta.status_code == 302
    assert respuesta.url == reverse(
        "detalle_producto",
        args=[producto_carrito.id]
    )

    session = client.session

    assert str(producto_carrito.id) not in session.get("carrito", {})


# Comprueba que se puede actualizar la cantidad de un producto.
@pytest.mark.django_db
def test_actualizar_cantidad_del_carrito(client, producto_carrito):
    guardar_producto_en_carrito(
        client,
        producto_carrito.id,
        2
    )

    respuesta = client.post(
        reverse("actualizar_carrito", args=[producto_carrito.id]),
        {"cantidad": 5}
    )

    assert respuesta.status_code == 302

    session = client.session

    assert session["carrito"][str(producto_carrito.id)] == 5


# Comprueba que no se puede actualizar una cantidad superior al stock.
@pytest.mark.django_db
def test_no_actualizar_cantidad_superior_al_stock(client, producto_carrito):
    guardar_producto_en_carrito(
        client,
        producto_carrito.id,
        2
    )

    respuesta = client.post(
        reverse("actualizar_carrito", args=[producto_carrito.id]),
        {"cantidad": 15}
    )

    assert respuesta.status_code == 302

    session = client.session

    assert session["carrito"][str(producto_carrito.id)] == 2


# Comprueba que actualizar la cantidad a cero retira el producto.
@pytest.mark.django_db
def test_actualizar_cantidad_cero_retira_producto(client, producto_carrito):
    guardar_producto_en_carrito(
        client,
        producto_carrito.id,
        2
    )

    respuesta = client.post(
        reverse("actualizar_carrito", args=[producto_carrito.id]),
        {"cantidad": 0}
    )

    assert respuesta.status_code == 302

    session = client.session

    assert str(producto_carrito.id) not in session.get("carrito", {})


# Comprueba que se puede quitar un producto del carrito.
@pytest.mark.django_db
def test_quitar_producto_del_carrito(client, producto_carrito):
    guardar_producto_en_carrito(
        client,
        producto_carrito.id,
        3
    )

    respuesta = client.post(
        reverse("quitar_del_carrito", args=[producto_carrito.id])
    )

    assert respuesta.status_code == 302

    session = client.session

    assert str(producto_carrito.id) not in session.get("carrito", {})


# Comprueba que se pueden retirar todos los productos del carrito.
@pytest.mark.django_db
def test_vaciar_carrito(client, producto_carrito):
    guardar_producto_en_carrito(
        client,
        producto_carrito.id,
        3
    )

    respuesta = client.post(
        reverse("vaciar_carrito")
    )

    assert respuesta.status_code == 302

    session = client.session

    assert session["carrito"] == {}


# Comprueba que se calculan correctamente el subtotal y el total.
@pytest.mark.django_db
def test_calcular_total_del_carrito(client, producto_carrito):
    guardar_producto_en_carrito(
        client,
        producto_carrito.id,
        3
    )

    respuesta = client.get(reverse("ver_carrito"))

    assert respuesta.status_code == 200
    assert respuesta.context["total"] == Decimal("30000.00")
    assert respuesta.context["items"][0]["subtotal"] == Decimal("30000.00")


# Comprueba que el contador del carrito se comparte con las plantillas.
@pytest.mark.django_db
def test_contador_de_unidades_del_carrito(client, producto_carrito):
    guardar_producto_en_carrito(
        client,
        producto_carrito.id,
        4
    )

    respuesta = client.get(reverse("ver_carrito"))

    assert respuesta.context["carrito_cantidad"] == 4


# Comprueba que las operaciones del carrito requieren POST.
@pytest.mark.parametrize(
    "nombre_url, necesita_id",
    [
        ("agregar_al_carrito", True),
        ("actualizar_carrito", True),
        ("quitar_del_carrito", True),
        ("vaciar_carrito", False),
    ]
)
@pytest.mark.django_db
def test_operaciones_carrito_requieren_post(
    client,
    producto_carrito,
    nombre_url,
    necesita_id
):
    if necesita_id:
        url = reverse(nombre_url, args=[producto_carrito.id])
    else:
        url = reverse(nombre_url)

    respuesta = client.get(url)

    assert respuesta.status_code == 405

# ==========================================================
# PRUEBAS DE VALIDACIÓN DE VALORES NUMÉRICOS
# ==========================================================

# Comprueba que el total de un pedido no pueda ser negativo.
@pytest.mark.django_db
def test_pedido_no_acepta_total_negativo():

    cliente = User.objects.create_user(
        username="cliente_total_negativo",
        password="ClavePrueba123"
    )

    pedido = Pedido(
        cliente=cliente,
        direccion_entrega="Calle 10",
        total=Decimal("-1000.00")
    )

    with pytest.raises(ValidationError):
        pedido.full_clean()


# Comprueba que un pedido sí pueda tener total igual a cero.
@pytest.mark.django_db
def test_pedido_acepta_total_cero():

    cliente = User.objects.create_user(
        username="cliente_total_cero",
        password="ClavePrueba123"
    )

    pedido = Pedido(
        cliente=cliente,
        direccion_entrega="Calle 10",
        total=Decimal("0.00")
    )

    pedido.full_clean()

    assert pedido.total == Decimal("0.00")


# Comprueba que la base de datos impida guardar un total negativo.
@pytest.mark.django_db
def test_base_datos_rechaza_total_negativo():

    cliente = User.objects.create_user(
        username="cliente_db_total",
        password="ClavePrueba123"
    )

    with pytest.raises(IntegrityError):
        with transaction.atomic():
            Pedido.objects.create(
                cliente=cliente,
                direccion_entrega="Calle 10",
                total=Decimal("-500.00")
            )


# Comprueba que el precio unitario no pueda ser negativo.
@pytest.mark.django_db
def test_detalle_no_acepta_precio_unitario_negativo():

    cliente = User.objects.create_user(
        username="cliente_precio_negativo",
        password="ClavePrueba123"
    )

    categoria = Categoria.objects.create(
        nombre="Categoría precio negativo"
    )

    producto = Producto.objects.create(
        nombre="Producto de prueba",
        precio=Decimal("10000.00"),
        categoria=categoria
    )

    pedido = Pedido.objects.create(
        cliente=cliente,
        direccion_entrega="Calle 10"
    )

    detalle = DetallePedido(
        pedido=pedido,
        producto=producto,
        nombre_producto=producto.nombre,
        precio_unitario=Decimal("-100.00"),
        cantidad=1
    )

    with pytest.raises(ValidationError):
        detalle.full_clean()


# Comprueba que la cantidad de un detalle no pueda ser cero.
@pytest.mark.django_db
def test_detalle_no_acepta_cantidad_cero():

    cliente = User.objects.create_user(
        username="cliente_cantidad_cero",
        password="ClavePrueba123"
    )

    categoria = Categoria.objects.create(
        nombre="Categoría cantidad cero"
    )

    producto = Producto.objects.create(
        nombre="Producto de prueba",
        precio=Decimal("10000.00"),
        categoria=categoria
    )

    pedido = Pedido.objects.create(
        cliente=cliente,
        direccion_entrega="Calle 10"
    )

    detalle = DetallePedido(
        pedido=pedido,
        producto=producto,
        nombre_producto=producto.nombre,
        precio_unitario=Decimal("10000.00"),
        cantidad=0
    )

    with pytest.raises(ValidationError):
        detalle.full_clean()


# Comprueba que la base de datos impida guardar un precio negativo.
@pytest.mark.django_db
def test_base_datos_rechaza_precio_unitario_negativo():

    cliente = User.objects.create_user(
        username="cliente_db_precio",
        password="ClavePrueba123"
    )

    categoria = Categoria.objects.create(
        nombre="Categoría DB precio"
    )

    producto = Producto.objects.create(
        nombre="Producto de prueba",
        precio=Decimal("10000.00"),
        categoria=categoria
    )

    pedido = Pedido.objects.create(
        cliente=cliente,
        direccion_entrega="Calle 10"
    )

    with pytest.raises(IntegrityError):
        with transaction.atomic():
            DetallePedido.objects.create(
                pedido=pedido,
                producto=producto,
                nombre_producto=producto.nombre,
                precio_unitario=Decimal("-100.00"),
                cantidad=1
            )


# Comprueba que la base de datos impida guardar cantidad cero.
@pytest.mark.django_db
def test_base_datos_rechaza_cantidad_cero():

    cliente = User.objects.create_user(
        username="cliente_db_cantidad",
        password="ClavePrueba123"
    )

    categoria = Categoria.objects.create(
        nombre="Categoría DB cantidad"
    )

    producto = Producto.objects.create(
        nombre="Producto de prueba",
        precio=Decimal("10000.00"),
        categoria=categoria
    )

    pedido = Pedido.objects.create(
        cliente=cliente,
        direccion_entrega="Calle 10"
    )

    with pytest.raises(IntegrityError):
        with transaction.atomic():
            DetallePedido.objects.create(
                pedido=pedido,
                producto=producto,
                nombre_producto=producto.nombre,
                precio_unitario=Decimal("10000.00"),
                cantidad=0
            )
