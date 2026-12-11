
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.views.decorators.cache import never_cache

from .models import Perfil, Mascota
from .forms import MascotaForm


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
