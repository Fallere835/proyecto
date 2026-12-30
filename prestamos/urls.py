from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from .views import exportar_prestamos, mis_prestamos

urlpatterns = [
    path("", mis_prestamos, name="mis_prestamos"),
    path("exportar/", exportar_prestamos, name="exportar_prestamos"),
    path("ingresar/", LoginView.as_view(template_name="prestamos/ingresar.html"), name="ingresar"),
    path("salir/", LogoutView.as_view(), name="salir"),
]
