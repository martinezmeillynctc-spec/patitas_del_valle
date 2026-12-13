
from django.utils.html import escape

from app_usuarios.servicios_correo import enviar_correo_brevo


def enviar_notificacion_reserva(cita):
    """
    Envía al cliente una notificación cuando registra una reserva.
    """

    cliente = cita.cliente
    mascota = cita.mascota
    servicio = cita.servicio

    if not cliente.email:
        raise ValueError(
            "El cliente no tiene un correo electrónico registrado."
        )

    nombre_cliente = escape(
        cliente.first_name or cliente.username
    )
    nombre_mascota = escape(mascota.nombre)
    nombre_servicio = escape(servicio.nombre)

    fecha = cita.fecha.strftime("%d/%m/%Y")
    hora_inicio = cita.hora_inicio.strftime("%I:%M %p")
    hora_fin = cita.hora_fin.strftime("%I:%M %p")

    asunto = "Tu reserva fue registrada | Patitas del Valle"

    contenido_html = f"""
    <!DOCTYPE html>
    <html lang="es">
    <head>
        <meta charset="UTF-8">
        <title>Reserva registrada</title>
    </head>
    <body style="
        margin: 0;
        padding: 30px;
        background-color: #F7F1E8;
        font-family: Arial, sans-serif;
        color: #49382F;
    ">
        <div style="
            max-width: 600px;
            margin: auto;
            padding: 30px;
            background-color: #FFFEFB;
            border-radius: 12px;
        ">
            <h1 style="color: #263A32;">
                ¡Hola, {nombre_cliente}!
            </h1>

            <p>
                Tu reserva en Patitas del Valle fue registrada
                correctamente.
            </p>

            <h2 style="color: #263A32;">
                Detalles de tu reserva
            </h2>

            <p><strong>Mascota:</strong> {nombre_mascota}</p>
            <p><strong>Servicio:</strong> {nombre_servicio}</p>
            <p><strong>Fecha:</strong> {fecha}</p>
            <p><strong>Hora de inicio:</strong> {hora_inicio}</p>
            <p><strong>Hora de finalización:</strong> {hora_fin}</p>

            <p>
                Tu reserva también fue agregada al carrito.
                Puedes continuar con el proceso de compra desde allí.
            </p>

            <p style="color: #87977D;">
                Gracias por confiar en Patitas del Valle.
            </p>
        </div>
    </body>
    </html>
    """

    contenido_texto = (
        f"Hola, {nombre_cliente}.\n\n"
        "Tu reserva en Patitas del Valle fue registrada correctamente.\n\n"
        f"Mascota: {mascota.nombre}\n"
        f"Servicio: {servicio.nombre}\n"
        f"Fecha: {fecha}\n"
        f"Hora de inicio: {hora_inicio}\n"
        f"Hora de finalización: {hora_fin}\n\n"
        "Tu reserva también fue agregada al carrito."
    )

    return enviar_correo_brevo(
        destinatario=cliente.email,
        asunto=asunto,
        contenido_html=contenido_html,
        contenido_texto=contenido_texto
    )
