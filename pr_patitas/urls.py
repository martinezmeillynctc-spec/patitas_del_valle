
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('app_usuarios.urls')),
    path("tienda/", include("app_pedidos.urls")),
    path("catalogo/", include("app_catalogo.urls")),
    path("agenda/", include("app_agenda.urls")),
]

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
