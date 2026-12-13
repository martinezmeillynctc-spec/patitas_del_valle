
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST

from .models import Cita
from .forms import CitaForm
from .servicios_correo import enviar_notificacion_reserva

from app_pedidos.carrito import agregar_cita


@login_required
def listar_citas(request):
    citas = Cita.objects.filter(
        cliente=request.user
    ).select_related(
        "mascota",
        "servicio"
    )

    return render(
        request,
        "app_agenda/listar_citas.html",
        {"citas": citas}
    )


@login_required
def reservar_cita(request):
    if request.method == "POST":
        formulario = CitaForm(
            request.POST,
            usuario=request.user
        )

        if formulario.is_valid():
            cita = formulario.save(commit=False)
            cita.cliente = request.user
            cita.hora_fin = formulario.hora_fin_calculada
            cita.save()

            # Agregar la reserva al carrito.
            agregar_cita(request, cita.id)

            # Enviar notificación por correo.
            try:
                enviar_notificacion_reserva(cita)

                messages.success(
                    request,
                    "Tu reserva fue registrada y agregada al carrito. "
                    "También enviamos una notificación a tu correo."
                )

            except Exception:
                messages.warning(
                    request,
                    "Tu reserva fue registrada y agregada al carrito, "
                    "pero no pudimos enviar el correo de notificación."
                )

            return redirect("ver_carrito")

    else:
        formulario = CitaForm(usuario=request.user)

    return render(
        request,
        "app_agenda/reservar_cita.html",
        {"formulario": formulario}
    )


@login_required
@require_POST
def cancelar_cita(request, id):
    cita = get_object_or_404(
        Cita,
        id=id,
        cliente=request.user
    )

    if cita.estado not in ["PENDIENTE", "CONFIRMADA"]:
        messages.error(
            request,
            "Esta cita no se puede cancelar."
        )

        return redirect("listar_citas")

    cita.estado = "CANCELADA"
    cita.save(update_fields=["estado"])

    messages.success(
        request,
        "La cita fue cancelada correctamente."
    )

    return redirect("listar_citas")
