
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.models import User
from django.views.decorators.http import require_POST
from django.views.decorators.cache import never_cache

from .models import Perfil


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

        if User.objects.filter(username=username).exists():
            errores.append('El nombre de usuario ya está registrado.')

        if User.objects.filter(email=correo).exists():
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
            password=password
        )

        Perfil.objects.create(
            usuario=usuario,
            telefono=telefono,
            direccion=direccion,
            barrio=barrio
        )

        messages.success(
            request,
            'Tu cuenta fue creada correctamente. Ya puedes iniciar sesión.'
        )

        return redirect('iniciar_sesion')

    return render(request, 'app_usuarios/registro.html')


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
            messages.success(request, '¡Bienvenido a Patitas del Valle!')
            return redirect('inicio')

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

