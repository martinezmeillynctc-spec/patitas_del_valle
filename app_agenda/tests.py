import pytest

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from datetime import date, time
from django.contrib.auth.models import User
from django.db.models.deletion import ProtectedError
from app_usuarios.models import Mascota
from app_catalogo.models import Categoria, Servicio
from .models import Horario, Cita
from decimal import Decimal


# Comprueba que se puede crear un horario.
@pytest.mark.django_db
def test_crear_horario():

    horario = Horario.objects.create(
        dia=1,
        hora_apertura=time(8, 0),
        hora_cierre=time(17, 0)
    )

    assert horario.dia == 1
    assert horario.hora_apertura == time(8, 0)
    assert horario.hora_cierre == time(17, 0)
    assert horario.activo is True


# Comprueba que los horarios se ordenan por día.
@pytest.mark.django_db
def test_horarios_se_ordenan_por_dia():

    domingo = Horario.objects.create(
        dia=7,
        hora_apertura=time(8, 0),
        hora_cierre=time(12, 0)
    )

    lunes = Horario.objects.create(
        dia=1,
        hora_apertura=time(8, 0),
        hora_cierre=time(17, 0)
    )

    horarios = list(Horario.objects.all())

    assert horarios[0] == lunes
    assert horarios[1] == domingo


# Comprueba que no se puede repetir un día en los horarios.
@pytest.mark.django_db
def test_no_repetir_dia_en_horarios():

    Horario.objects.create(
        dia=1,
        hora_apertura=time(8, 0),
        hora_cierre=time(17, 0)
    )

    with pytest.raises(Exception):
        Horario.objects.create(
            dia=1,
            hora_apertura=time(9, 0),
            hora_cierre=time(18, 0)
        )


# Comprueba que se puede crear una cita.
@pytest.mark.django_db
def test_crear_cita():

    cliente = User.objects.create_user(
        username="cliente_agenda",
        password="ClavePrueba123"
    )

    mascota = Mascota.objects.create(
        propietario=cliente,
        nombre="Luna",
        especie="Perro",
        raza="Criollo",
        edad_anios=3,
        sexo="H"
    )

    servicio = Servicio.objects.create(
        nombre="Consulta veterinaria",
        tipo="VETERINARIA",
        descripcion="Consulta general",
        precio=Decimal("50000.00"),
        duracion_minutos=30
    )

    cita = Cita.objects.create(
        cliente=cliente,
        mascota=mascota,
        servicio=servicio,
        fecha=date(2027, 1, 15),
        hora_inicio=time(9, 0),
        hora_fin=time(9, 30)
    )

    assert cita.cliente == cliente
    assert cita.mascota == mascota
    assert cita.servicio == servicio
    assert cita.estado == "PENDIENTE"


# Comprueba que una cita tiene estado pendiente por defecto.
@pytest.mark.django_db
def test_cita_tiene_estado_predeterminado():

    cliente = User.objects.create_user(
        username="cliente_estado",
        password="ClavePrueba123"
    )

    mascota = Mascota.objects.create(
        propietario=cliente,
        nombre="Max",
        especie="Perro",
        raza="Labrador",
        edad_anios=2,
        sexo="M"
    )

    servicio = Servicio.objects.create(
        nombre="Peluquería canina",
        tipo="PELUQUERIA",
        descripcion="Baño y peluquería",
        precio=Decimal("35000.00"),
        duracion_minutos=60
    )

    cita = Cita.objects.create(
        cliente=cliente,
        mascota=mascota,
        servicio=servicio,
        fecha=date(2027, 1, 16),
        hora_inicio=time(10, 0),
        hora_fin=time(11, 0)
    )

    assert cita.estado == "PENDIENTE"
    assert cita.observaciones == ""


# Comprueba que las citas se ordenan por fecha y hora.
@pytest.mark.django_db
def test_citas_se_ordenan_por_fecha_y_hora():

    cliente = User.objects.create_user(
        username="cliente_orden",
        password="ClavePrueba123"
    )

    mascota = Mascota.objects.create(
        propietario=cliente,
        nombre="Toby",
        especie="Perro",
        raza="Beagle",
        edad_anios=4,
        sexo="M"
    )

    servicio = Servicio.objects.create(
        nombre="Paseo",
        tipo="PASEO",
        descripcion="Paseo para mascotas",
        precio=Decimal("20000.00"),
        duracion_minutos=30
    )

    cita_tarde = Cita.objects.create(
        cliente=cliente,
        mascota=mascota,
        servicio=servicio,
        fecha=date(2027, 1, 15),
        hora_inicio=time(11, 0),
        hora_fin=time(11, 30)
    )

    cita_temprana = Cita.objects.create(
        cliente=cliente,
        mascota=mascota,
        servicio=servicio,
        fecha=date(2027, 1, 15),
        hora_inicio=time(9, 0),
        hora_fin=time(9, 30)
    )

    citas = list(Cita.objects.all())

    assert citas[0] == cita_temprana
    assert citas[1] == cita_tarde


# Comprueba que no se puede eliminar una mascota con citas.
@pytest.mark.django_db
def test_no_eliminar_mascota_con_citas():

    cliente = User.objects.create_user(
        username="cliente_mascota",
        password="ClavePrueba123"
    )

    mascota = Mascota.objects.create(
        propietario=cliente,
        nombre="Nina",
        especie="Gato",
        raza="Criollo",
        edad_anios=2,
        sexo="H"
    )

    servicio = Servicio.objects.create(
        nombre="Consulta para gatos",
        tipo="VETERINARIA",
        descripcion="Consulta veterinaria",
        precio=Decimal("45000.00"),
        duracion_minutos=30
    )

    Cita.objects.create(
        cliente=cliente,
        mascota=mascota,
        servicio=servicio,
        fecha=date(2027, 1, 17),
        hora_inicio=time(8, 0),
        hora_fin=time(8, 30)
    )

    with pytest.raises(ProtectedError):
        mascota.delete()


# Comprueba que no se puede eliminar un servicio con citas.
@pytest.mark.django_db
def test_no_eliminar_servicio_con_citas():

    cliente = User.objects.create_user(
        username="cliente_servicio",
        password="ClavePrueba123"
    )

    mascota = Mascota.objects.create(
        propietario=cliente,
        nombre="Rocky",
        especie="Perro",
        raza="Criollo",
        edad_anios=5,
        sexo="M"
    )

    servicio = Servicio.objects.create(
        nombre="Paseo especial",
        tipo="PASEO",
        descripcion="Paseo de prueba",
        precio=Decimal("25000.00"),
        duracion_minutos=45
    )

    Cita.objects.create(
        cliente=cliente,
        mascota=mascota,
        servicio=servicio,
        fecha=date(2027, 1, 18),
        hora_inicio=time(9, 0),
        hora_fin=time(9, 45)
    )

    with pytest.raises(ProtectedError):
        servicio.delete()


# Comprueba que no se puede eliminar un cliente con citas.
@pytest.mark.django_db
def test_no_eliminar_cliente_con_citas():

    cliente = User.objects.create_user(
        username="cliente_protegido",
        password="ClavePrueba123"
    )

    mascota = Mascota.objects.create(
        propietario=cliente,
        nombre="Milo",
        especie="Gato",
        raza="Criollo",
        edad_anios=1,
        sexo="M"
    )

    servicio = Servicio.objects.create(
        nombre="Peluquería felina",
        tipo="PELUQUERIA",
        descripcion="Servicio de peluquería",
        precio=Decimal("30000.00"),
        duracion_minutos=40
    )

    Cita.objects.create(
        cliente=cliente,
        mascota=mascota,
        servicio=servicio,
        fecha=date(2027, 1, 19),
        hora_inicio=time(10, 0),
        hora_fin=time(10, 40)
    )

    with pytest.raises(ProtectedError):
        cliente.delete()


# ==========================================================
# PRUEBAS DE VALIDACIÓN DEL DÍA DE LA SEMANA
# ==========================================================

# Comprueba que el día lunes (1) sea válido.
@pytest.mark.django_db
def test_horario_acepta_dia_minimo():

    horario = Horario(
        dia=1,
        hora_apertura=time(8, 0),
        hora_cierre=time(17, 0)
    )

    horario.full_clean()

    assert horario.dia == 1


# Comprueba que el día domingo (7) sea válido.
@pytest.mark.django_db
def test_horario_acepta_dia_maximo():

    horario = Horario(
        dia=7,
        hora_apertura=time(8, 0),
        hora_cierre=time(17, 0)
    )

    horario.full_clean()

    assert horario.dia == 7


# Comprueba que Django rechace el día 0.
@pytest.mark.django_db
def test_horario_rechaza_dia_cero():

    horario = Horario(
        dia=0,
        hora_apertura=time(8, 0),
        hora_cierre=time(17, 0)
    )

    with pytest.raises(ValidationError):
        horario.full_clean()


# Comprueba que Django rechace el día 8.
@pytest.mark.django_db
def test_horario_rechaza_dia_ocho():

    horario = Horario(
        dia=8,
        hora_apertura=time(8, 0),
        hora_cierre=time(17, 0)
    )

    with pytest.raises(ValidationError):
        horario.full_clean()


# Comprueba que la base de datos rechace días fuera del rango.
@pytest.mark.django_db
@pytest.mark.parametrize("dia_invalido", [0, 8])
def test_base_datos_rechaza_dias_fuera_del_rango(dia_invalido):

    with pytest.raises(IntegrityError):
        with transaction.atomic():
            Horario.objects.create(
                dia=dia_invalido,
                hora_apertura=time(8, 0),
                hora_cierre=time(17, 0)
            )

