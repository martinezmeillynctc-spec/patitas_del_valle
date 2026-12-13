
from django.contrib.auth.tokens import default_token_generator
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.html import escape
from django.utils.http import urlsafe_base64_encode


def construir_correo_verificacion(request, usuario):
    """
    Genera el enlace único de verificación y el contenido del correo.
    """

    uid = urlsafe_base64_encode(force_bytes(usuario.pk))

    token = default_token_generator.make_token(usuario)

    ruta = reverse(
        'verificar_correo',
        kwargs={
            'uidb64': uid,
            'token': token,
        }
    )

    enlace = request.build_absolute_uri(ruta)

    nombre = escape(usuario.first_name or usuario.username)

    asunto = 'Verifica tu correo electrónico | Patitas del Valle'

    contenido_html = f"""
    <html>
        <body style="font-family: Arial, sans-serif; color: #49382F;">
            <div style="max-width: 600px; margin: auto; padding: 30px;">
                <h1 style="color: #263A32;">
                    ¡Bienvenido a Patitas del Valle!
                </h1>

                <p>Hola, {nombre}.</p>

                <p>
                    Gracias por registrarte en Patitas del Valle.
                    Para activar tu cuenta, confirma tu dirección
                    de correo electrónico.
                </p>

                <p style="text-align: center; margin: 30px 0;">
                    <a href="{escape(enlace)}"
                       style="background-color: #263A32;
                              color: white;
                              padding: 14px 25px;
                              text-decoration: none;
                              border-radius: 6px;">
                        Verificar mi correo
                    </a>
                </p>

                <p>
                    Si no solicitaste esta cuenta, puedes ignorar
                    este mensaje.
                </p>

                <p>Patitas del Valle</p>
            </div>
        </body>
    </html>
    """

    contenido_texto = (
        f'Hola, {usuario.first_name or usuario.username}.\n\n'
        'Gracias por registrarte en Patitas del Valle.\n'
        'Para activar tu cuenta, visita el siguiente enlace:\n\n'
        f'{enlace}\n\n'
        'Si no solicitaste esta cuenta, ignora este mensaje.'
    )

    return asunto, contenido_html, contenido_texto
