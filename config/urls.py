from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.views.generic import TemplateView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", TemplateView.as_view(template_name="home.html"), name="home"),
    path("accounts/", include("accounts.urls")),
    path("technicians/", include("technicians.urls")),
    path("catalog/", include("catalog.urls")),
    path("solicitudes/", include("service_requests.urls")),
    path("comunidad/", include("community.urls")),
    path("facturacion/", include("billing.urls")),
    path("notificaciones/", include("notifications.urls")),
    path("cuenta/", include("stage4.urls")),
    # Compatibilidad con enlaces antiguos compartidos como /etapa4/premium/.
    path("etapa4/", include(("stage4.urls", "stage4"), namespace="stage4_legacy")),
    path("modulos/", include("fieldservice.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
