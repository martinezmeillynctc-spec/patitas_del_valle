
import requests

from django.conf import settings


def enviar_correo_brevo(destinatario, asunto, contenido_html, contenido_texto=''):
    """
    Envía un correo transaccional mediante la API de Brevo.
    """

    if not settings.BREVO_API_KEY:
        raise ValueError('No está configurada la clave API de Brevo.')

    if not settings.BREVO_SENDER_EMAIL:
        raise ValueError('No está configurado el correo remitente de Brevo.')

    url = settings.BREVO_API_URL

    encabezados = {
        'accept': 'application/json',
        'api-key': settings.BREVO_API_KEY,
        'content-type': 'application/json',
    }

    datos = {
        'sender': {
            'name': settings.BREVO_SENDER_NAME,
            'email': settings.BREVO_SENDER_EMAIL,
        },
        'to': [
            {
                'email': destinatario,
            }
        ],
        'subject': asunto,
        'htmlContent': contenido_html,
    }

    if contenido_texto:
        datos['textContent'] = contenido_texto

    respuesta = requests.post(
        url,
        headers=encabezados,
        json=datos,
        timeout=15,
    )

    respuesta.raise_for_status()

    return respuesta.json()
