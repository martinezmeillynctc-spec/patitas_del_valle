from django.urls import path
from . import views

urlpatterns = [
    path('', views.inicio, name='inicio'),

    # Registro y autenticación
    path('registro', views.registro, name='registro'),
    path('iniciar_sesion', views.iniciar_sesion, name='iniciar_sesion'),
    path('cerrar_sesion', views.cerrar_sesion, name='cerrar_sesion'),

    # Verificación del correo electrónico
    path('verificar-correo/<uidb64>/<token>', views.verificar_correo, name='verificar_correo'),
    
    # Gestión de mascotas
    path('mascotas', views.listar_mascotas, name='listar_mascotas'),
    path('mascotas/registrar', views.registrar_mascota, name='registrar_mascota'),
    path('mascotas/editar/<int:id>', views.editar_mascota, name='editar_mascota'),
    path('mascotas/eliminar/<int:id>', views.eliminar_mascota, name='eliminar_mascota'),
]