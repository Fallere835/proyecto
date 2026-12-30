"""Crea cuentas y préstamos ficticios para la actividad de clase."""

from datetime import date

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from prestamos.models import Prestamo

CLAVE_DEMO = "Biblioteca-Aula-26!"
CUENTAS = (("ana", False), ("bruno", False), ("encargada", True))
PRESTAMOS = (
    ("ana", "El viaje de las estrellas", date(2026, 5, 4), date(2026, 5, 18)),
    ("ana", "Mapa de los pájaros", date(2026, 5, 5), date(2026, 5, 20)),
    ("bruno", "Historias de la lluvia", date(2026, 5, 6), date(2026, 5, 21)),
)


class Command(BaseCommand):
    help = "Crea los datos ficticios de la biblioteca de aula."

    @transaction.atomic
    def handle(self, *args, **options):
        Usuario = get_user_model()
        cuentas = {}
        nuevas = []
        for nombre, es_staff in CUENTAS:
            usuario = Usuario.objects.filter(username=nombre).first()
            if usuario is None:
                usuario = Usuario.objects.create_user(
                    username=nombre,
                    password=CLAVE_DEMO,
                    is_staff=es_staff,
                )
                nuevas.append(nombre)
            elif usuario.is_staff != es_staff or usuario.is_superuser:
                raise CommandError(
                    f"La cuenta {nombre} ya existe con otro rol. Usa una base de práctica nueva."
                )
            cuentas[nombre] = usuario

        if "encargada" in nuevas:
            permisos = Permission.objects.filter(
                content_type__app_label="prestamos",
                content_type__model="prestamo",
                codename__in=("view_prestamo", "add_prestamo", "change_prestamo"),
            )
            if permisos.count() != 3:
                raise CommandError("Aplica primero las migraciones con manage.py migrate.")
            cuentas["encargada"].user_permissions.add(*permisos)

        for nombre, titulo, inicio, devolucion in PRESTAMOS:
            lector = cuentas[nombre]
            if not Prestamo.objects.filter(lector=lector, titulo=titulo).exists():
                Prestamo.objects.create(
                    lector=lector,
                    titulo=titulo,
                    fecha_prestamo=inicio,
                    fecha_devolucion=devolucion,
                )

        self.stdout.write(self.style.SUCCESS("Demostración preparada."))
        if nuevas:
            self.stdout.write("Cuentas nuevas: " + ", ".join(nuevas))
            self.stdout.write("Contraseña ficticia inicial: " + CLAVE_DEMO)
        self.stdout.write("Se conservaron las contraseñas de las cuentas existentes.")
