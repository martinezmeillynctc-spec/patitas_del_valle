
import pytest

from decimal import Decimal
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.urls import reverse

from .models import Perfil, Mascota
from .forms import MascotaForm


@pytest.mark.django_db
def test_crear_perfil():

    usuario = User.objects.create_user(
        username='usuario_prueba',
        password='ClavePrueba123'
    )

    perfil = Perfil.objects.create(
        usuario=usuario,
        telefono='3001234567',
        direccion='Calle 10',
        barrio='Centro'
    )

    assert perfil.usuario == usuario
    assert perfil.telefono == '3001234567'
    assert perfil.direccion == 'Calle 10'
    assert perfil.barrio == 'Centro'


@pytest.mark.django_db
def test_crear_mascota():

    usuario = User.objects.create_user(
        username='dueno_prueba',
        password='ClavePrueba123'
    )

    mascota = Mascota.objects.create(
        propietario=usuario,
        nombre='Luna',
        especie='PERRO',
        raza='Criolla',
        edad_anios=2,
        sexo='HEMBRA',
        observaciones='Mascota de prueba'
    )

    assert mascota.nombre == 'Luna'
    assert mascota.especie == 'PERRO'
    assert mascota.raza == 'Criolla'
    assert mascota.edad_anios == 2
    assert mascota.sexo == 'HEMBRA'
    assert mascota.propietario == usuario


@pytest.mark.django_db
def test_un_usuario_puede_tener_varias_mascotas():

    usuario = User.objects.create_user(
        username='usuario_mascotas',
        password='ClavePrueba123'
    )

    Mascota.objects.create(
        propietario=usuario,
        nombre='Luna',
        especie='PERRO',
        edad_anios=2
    )

    Mascota.objects.create(
        propietario=usuario,
        nombre='Michi',
        especie='GATO',
        edad_anios=1
    )

    assert usuario.mascotas.count() == 2


@pytest.mark.django_db
def test_usuario_sin_sesion_no_puede_ver_mascotas(client):

    respuesta = client.get(reverse('listar_mascotas'))

    assert respuesta.status_code == 302
    assert respuesta.url.startswith('/iniciar_sesion')


@pytest.mark.django_db
def test_usuario_autenticado_puede_ver_sus_mascotas(client):

    usuario = User.objects.create_user(
        username='usuario_listado',
        password='ClavePrueba123'
    )

    Mascota.objects.create(
        propietario=usuario,
        nombre='Luna',
        especie='PERRO',
        edad_anios=2
    )

    client.force_login(usuario)

    respuesta = client.get(reverse('listar_mascotas'))

    assert respuesta.status_code == 200
    assert b'Luna' in respuesta.content


@pytest.mark.django_db
def test_usuario_solo_puede_ver_sus_mascotas(client):

    usuario_uno = User.objects.create_user(
        username='usuario_uno',
        password='ClavePrueba123'
    )

    usuario_dos = User.objects.create_user(
        username='usuario_dos',
        password='ClavePrueba123'
    )

    Mascota.objects.create(
        propietario=usuario_uno,
        nombre='Luna',
        especie='PERRO',
        edad_anios=2
    )

    Mascota.objects.create(
        propietario=usuario_dos,
        nombre='Michi',
        especie='GATO',
        edad_anios=1
    )

    client.force_login(usuario_uno)

    respuesta = client.get(reverse('listar_mascotas'))

    assert respuesta.status_code == 200
    assert b'Luna' in respuesta.content
    assert b'Michi' not in respuesta.content


@pytest.mark.django_db
def test_usuario_no_puede_editar_mascota_ajena(client):

    pepito = User.objects.create_user(
        username='pepito',
        password='ClavePrueba123'
    )

    michi = User.objects.create_user(
        username='michi',
        password='ClavePrueba123'
    )

    mascota = Mascota.objects.create(
        propietario=pepito,
        nombre='Luna',
        especie='PERRO',
        edad_anios=2
    )

    client.force_login(michi)

    respuesta = client.get(
        reverse('editar_mascota', args=[mascota.id])
    )

    assert respuesta.status_code == 404


@pytest.mark.django_db
def test_usuario_no_puede_eliminar_mascota_ajena(client):

    pepito = User.objects.create_user(
        username='pepito',
        password='ClavePrueba123'
    )

    michi = User.objects.create_user(
        username='michi',
        password='ClavePrueba123'
    )

    mascota = Mascota.objects.create(
        propietario=pepito,
        nombre='Luna',
        especie='PERRO',
        edad_anios=2
    )

    client.force_login(michi)

    respuesta = client.post(
        reverse('eliminar_mascota', args=[mascota.id])
    )

    assert respuesta.status_code == 404
    assert Mascota.objects.filter(id=mascota.id).exists()


@pytest.mark.django_db
def test_usuario_puede_eliminar_su_mascota(client):

    pepito = User.objects.create_user(
        username='pepito',
        password='ClavePrueba123'
    )

    mascota = Mascota.objects.create(
        propietario=pepito,
        nombre='Luna',
        especie='PERRO',
        edad_anios=2
    )

    client.force_login(pepito)

    respuesta = client.post(
        reverse('eliminar_mascota', args=[mascota.id])
    )

    assert respuesta.status_code == 302
    assert not Mascota.objects.filter(id=mascota.id).exists()


@pytest.mark.django_db
def test_formulario_rechaza_edad_mayor_a_50():

    formulario = MascotaForm(data={
        'nombre': 'Luna',
        'especie': 'PERRO',
        'raza': 'Criolla',
        'edad_anios': 60,
        'sexo': 'HEMBRA',
        'observaciones': 'Mascota de prueba',
    })

    assert not formulario.is_valid()
    assert 'edad_anios' in formulario.errors


@pytest.mark.django_db
def test_usuario_puede_registrar_mascota(client):

    pepito = User.objects.create_user(
        username='pepito',
        password='ClavePrueba123'
    )

    client.force_login(pepito)

    respuesta = client.post(
        reverse('registrar_mascota'),
        {
            'nombre': 'Toby',
            'especie': 'PERRO',
            'raza': 'Criollo',
            'edad_anios': 3,
            'sexo': 'MACHO',
            'observaciones': 'Mascota de prueba',
        }
    )

    assert respuesta.status_code == 302

    mascota = Mascota.objects.get(nombre='Toby')

    assert mascota.propietario == pepito
    assert mascota.edad_anios == 3


@pytest.mark.django_db
def test_usuario_puede_editar_su_mascota(client):

    pepito = User.objects.create_user(
        username='pepito',
        password='ClavePrueba123'
    )

    mascota = Mascota.objects.create(
        propietario=pepito,
        nombre='Toby',
        especie='PERRO',
        edad_anios=3
    )

    client.force_login(pepito)

    respuesta = client.post(
        reverse('editar_mascota', args=[mascota.id]),
        {
            'nombre': 'Toby actualizado',
            'especie': 'PERRO',
            'raza': 'Labrador',
            'edad_anios': 4,
            'sexo': 'MACHO',
            'observaciones': 'Datos actualizados',
        }
    )

    assert respuesta.status_code == 302

    mascota.refresh_from_db()

    assert mascota.nombre == 'Toby actualizado'
    assert mascota.raza == 'Labrador'
    assert mascota.edad_anios == 4


@pytest.mark.django_db
def test_usuario_sin_sesion_no_puede_registrar_mascota(client):

    respuesta = client.get(reverse('registrar_mascota'))

    assert respuesta.status_code == 302
    assert respuesta.url.startswith('/iniciar_sesion')


@pytest.mark.django_db
def test_usuario_sin_sesion_no_puede_editar_mascota(client):

    pepito = User.objects.create_user(
        username='pepito',
        password='ClavePrueba123'
    )

    mascota = Mascota.objects.create(
        propietario=pepito,
        nombre='Toby',
        especie='PERRO',
        edad_anios=3
    )

    respuesta = client.get(
        reverse('editar_mascota', args=[mascota.id])
    )

    assert respuesta.status_code == 302
    assert respuesta.url.startswith('/iniciar_sesion')


# PRUEBAS DE VALIDACIÓN DE EDAD


@pytest.mark.django_db
def test_formulario_acepta_edad_cero():

    formulario = MascotaForm(data={
        'nombre': 'Luna',
        'especie': 'PERRO',
        'edad_anios': 0,
    })

    assert formulario.is_valid(), formulario.errors


@pytest.mark.django_db
def test_formulario_acepta_edad_50():

    formulario = MascotaForm(data={
        'nombre': 'Luna',
        'especie': 'PERRO',
        'edad_anios': 50,
    })

    assert formulario.is_valid(), formulario.errors


@pytest.mark.django_db
def test_formulario_rechaza_edad_negativa():

    formulario = MascotaForm(data={
        'nombre': 'Luna',
        'especie': 'PERRO',
        'edad_anios': -1,
    })

    assert not formulario.is_valid()
    assert 'edad_anios' in formulario.errors


@pytest.mark.django_db
def test_modelo_rechaza_edad_mayor_a_50():

    usuario = User.objects.create_user(
        username='usuario_edad',
        password='ClavePrueba123'
    )

    mascota = Mascota(
        propietario=usuario,
        nombre='Luna',
        especie='PERRO',
        edad_anios=51
    )

    with pytest.raises(ValidationError):
        mascota.full_clean()


@pytest.mark.django_db
def test_base_datos_rechaza_edad_mayor_a_50():

    usuario = User.objects.create_user(
        username='usuario_bd',
        password='ClavePrueba123'
    )

    with pytest.raises(IntegrityError):
        with transaction.atomic():
            Mascota.objects.create(
                propietario=usuario,
                nombre='Luna',
                especie='PERRO',
                edad_anios=51
            )
