
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib.auth.tokens import default_token_generator
from django.core.validators import EmailValidator
from django.core.exceptions import ValidationError
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode
from django.views.decorators.http import require_POST
from django.views.decorators.cache import never_cache

import requests

from .models import Perfil, Mascota
from .forms import MascotaForm
from .servicios_correo import enviar_correo_brevo
from .servicios_verificacion import construir_correo_verificacion


def registro(request):
    if request.user.is_authenticated:
        return redirect('inicio')

    if request.method == 'POST':
        nombre = request.POST.get('nombre', '').strip()
        apellido = request.POST.get('apellido', '').strip()
        username = request.POST.get('username', '').strip()
        correo = request.POST.get('correo', '').strip()
        telefono = request.POST.get('telefono', '').strip()
        direccion = request.POST.get('direccion', '').strip()
        barrio = request.POST.get('barrio', '').strip()
        password = request.POST.get('password', '')
        confirmar_password = request.POST.get('confirmar_password', '')

        errores = []

        if not all([nombre, apellido, username, correo, password]):
            errores.append('Todos los campos obligatorios deben completarse.')

        if username and User.objects.filter(
            username__iexact=username
        ).exists():
            errores.append('El nombre de usuario ya está registrado.')

        if correo:
            try:
                EmailValidator()(correo)
            except ValidationError:
                errores.append('Ingresa una dirección de correo electrónico válida.')

            if User.objects.filter(email__iexact=correo).exists():
                errores.append('El correo electrónico ya está registrado.')

        if password != confirmar_password:
            errores.append('Las contraseñas no coinciden.')

        if len(password) < 8:
            errores.append('La contraseña debe tener al menos 8 caracteres.')

        if errores:
            return render(
                request,
                'app_usuarios/registro.html',
                {'errores': errores}
            )

        usuario = User.objects.create_user(
            username=username,
            first_name=nombre,
            last_name=apellido,
            email=correo,
            password=password,
            is_active=False
        )

        Perfil.objects.create(
            usuario=usuario,
            telefono=telefono,
            direccion=direccion,
            barrio=barrio
        )

        try:
            asunto, contenido_html, contenido_texto = (
                construir_correo_verificacion(request, usuario)
            )

            enviar_correo_brevo(
                destinatario=correo,
                asunto=asunto,
                contenido_html=contenido_html,
                contenido_texto=contenido_texto
            )

        except (requests.RequestException, ValueError):
            usuario.delete()

            errores.append(
                'No fue posible enviar el correo de verificación. '
                'Verifica la configuración e inténtalo nuevamente.'
            )

            return render(
                request,
                'app_usuarios/registro.html',
                {'errores': errores}
            )

        messages.success(
            request,
            'Tu cuenta fue creada. Revisa tu correo electrónico '
            'y abre el enlace de verificación para activarla.'
        )

        return redirect('iniciar_sesion')

    return render(request, 'app_usuarios/registro.html')


def verificar_correo(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        usuario = User.objects.get(pk=uid)

    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        usuario = None

    if usuario is None:
        messages.error(
            request,
            'El enlace de verificación no es válido.'
        )
        return redirect('iniciar_sesion')

    if usuario.is_active:
        messages.info(
            request,
            'Tu correo electrónico ya había sido verificado.'
        )
        return redirect('iniciar_sesion')

    if default_token_generator.check_token(usuario, token):
        usuario.is_active = True
        usuario.save(update_fields=['is_active'])

        messages.success(
            request,
            '¡Tu correo fue verificado correctamente! '
            'Ya puedes iniciar sesión.'
        )

    else:
        messages.error(
            request,
            'El enlace de verificación no es válido o ha expirado.'
        )

    return redirect('iniciar_sesion')


def iniciar_sesion(request):
    if request.user.is_authenticated:
        return redirect('inicio')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        usuario = authenticate(
            request,
            username=username,
            password=password
        )

        if usuario is not None:
            login(request, usuario)

            messages.success(
                request,
                '¡Bienvenido a Patitas del Valle!'
            )

            return redirect('inicio')

        usuario_pendiente = User.objects.filter(
            username__iexact=username
        ).first()

        if (
            usuario_pendiente
            and not usuario_pendiente.is_active
            and usuario_pendiente.check_password(password)
        ):
            errores = [
                'Debes verificar tu correo electrónico antes de iniciar sesión. '
                'Revisa tu bandeja de entrada.'
            ]
        else:
            errores = ['Usuario o contraseña incorrectos.']

        return render(
            request,
            'app_usuarios/iniciar_sesion.html',
            {'errores': errores}
        )

    return render(request, 'app_usuarios/iniciar_sesion.html')


@never_cache
@require_POST
def cerrar_sesion(request):
    logout(request)
    messages.success(request, 'Tu sesión se cerró correctamente.')
    return redirect('inicio')


def inicio(request):
    return render(request, 'inicio.html')


@login_required
def listar_mascotas(request):
    mascotas = Mascota.objects.filter(
        propietario=request.user
    )

    return render(
        request,
        'app_usuarios/listar_mascotas.html',
        {'mascotas': mascotas}
    )


@login_required
def registrar_mascota(request):
    if request.method == 'POST':
        formulario = MascotaForm(
            request.POST,
            request.FILES
        )

        if formulario.is_valid():
            mascota = formulario.save(commit=False)
            mascota.propietario = request.user
            mascota.save()

            messages.success(
                request,
                'La mascota se registró correctamente.'
            )

            return redirect('listar_mascotas')

    else:
        formulario = MascotaForm()

    return render(
        request,
        'app_usuarios/registrar_mascota.html',
        {'formulario': formulario}
    )


@login_required
def editar_mascota(request, id):
    mascota = get_object_or_404(
        Mascota,
        id=id,
        propietario=request.user
    )

    if request.method == 'POST':
        formulario = MascotaForm(
            request.POST,
            request.FILES,
            instance=mascota
        )

        if formulario.is_valid():
            formulario.save()

            messages.success(
                request,
                'Los datos de la mascota se actualizaron correctamente.'
            )

            return redirect('listar_mascotas')

    else:
        formulario = MascotaForm(instance=mascota)

    return render(
        request,
        'app_usuarios/editar_mascota.html',
        {
            'formulario': formulario,
            'mascota': mascota
        }
    )


@login_required
@require_POST
def eliminar_mascota(request, id):
    mascota = get_object_or_404(
        Mascota,
        id=id,
        propietario=request.user
    )

    mascota.delete()

    messages.success(
        request,
        'La mascota se eliminó correctamente.'
    )

    return redirect('listar_mascotas')
