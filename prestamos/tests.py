from datetime import date, datetime
from io import BytesIO, StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from openpyxl import load_workbook

from .management.commands.preparar_demo import CLAVE_DEMO
from .models import Prestamo


class BibliotecaTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("preparar_demo", stdout=StringIO())
        Usuario = get_user_model()
        cls.ana = Usuario.objects.get(username="ana")
        cls.bruno = Usuario.objects.get(username="bruno")
        cls.encargada = Usuario.objects.get(username="encargada")

    def test_la_lista_exige_iniciar_sesion(self):
        self.assertRedirects(
            self.client.get(reverse("mis_prestamos")),
            reverse("ingresar") + "?next=/",
        )

    def test_cada_lector_ve_solo_sus_prestamos(self):
        self.client.force_login(self.ana)
        respuesta = self.client.get(reverse("mis_prestamos"), {"lector": self.bruno.pk})
        self.assertContains(respuesta, "El viaje de las estrellas")
        self.assertNotContains(respuesta, "Historias de la lluvia")

        self.client.force_login(self.bruno)
        respuesta = self.client.get(reverse("mis_prestamos"))
        self.assertContains(respuesta, "Historias de la lluvia")
        self.assertNotContains(respuesta, "El viaje de las estrellas")

    def test_lector_sin_prestamos_ve_mensaje_vacio(self):
        lectora = get_user_model().objects.create_user("carla")
        self.client.force_login(lectora)
        self.assertContains(self.client.get(reverse("mis_prestamos")), "Aún no tienes préstamos registrados")

    def test_descarga_excel_exige_iniciar_sesion(self):
        ruta = reverse("exportar_prestamos")
        self.assertRedirects(self.client.get(ruta), reverse("ingresar") + f"?next={ruta}")

    def test_excel_solo_incluye_prestamos_del_lector_en_sesion(self):
        self.client.force_login(self.ana)
        ruta = reverse("exportar_prestamos")
        self.assertContains(self.client.get(reverse("mis_prestamos")), f'href="{ruta}"')
        respuesta = self.client.get(ruta, {"lector": self.bruno.pk})
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta["Content-Disposition"], 'attachment; filename="mis_prestamos.xlsx"')
        self.assertEqual(
            respuesta["Content-Type"],
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        self.assertIn("no-store", respuesta["Cache-Control"])
        with BytesIO(b"".join(respuesta.streaming_content)) as archivo:
            hoja = load_workbook(archivo).active
            self.assertEqual(list(hoja.values), [
                ("Libro", "Fecha de préstamo", "Devolución prevista"),
                ("El viaje de las estrellas", datetime(2026, 5, 4), datetime(2026, 5, 18)),
                ("Mapa de los pájaros", datetime(2026, 5, 5), datetime(2026, 5, 20)),
            ])
            self.assertEqual(hoja["C2"].number_format, "dd/mm/yyyy")

        self.client.force_login(self.bruno)
        respuesta = self.client.get(ruta)
        with BytesIO(b"".join(respuesta.streaming_content)) as archivo:
            hoja = load_workbook(archivo).active
            self.assertEqual(list(hoja.values)[1:], [
                ("Historias de la lluvia", datetime(2026, 5, 6), datetime(2026, 5, 21)),
            ])

    def test_excel_de_lector_sin_prestamos_solo_incluye_encabezados(self):
        self.client.force_login(get_user_model().objects.create_user("carla"))
        respuesta = self.client.get(reverse("exportar_prestamos"))
        with BytesIO(b"".join(respuesta.streaming_content)) as archivo:
            hoja = load_workbook(archivo).active
            self.assertEqual(list(hoja.values), [("Libro", "Fecha de préstamo", "Devolución prevista")])

    def test_titulo_que_comienza_con_igual_se_exporta_como_texto(self):
        Prestamo.objects.create(
            lector=self.ana, titulo="=1+1", fecha_prestamo=date(2026, 5, 1),
            fecha_devolucion=date(2026, 5, 2),
        )
        self.client.force_login(self.ana)
        respuesta = self.client.get(reverse("exportar_prestamos"))
        with BytesIO(b"".join(respuesta.streaming_content)) as archivo:
            celda = load_workbook(archivo).active["A2"]
            self.assertEqual(celda.value, "=1+1")
            self.assertEqual(celda.data_type, "s")

    def test_lector_no_puede_abrir_panel(self):
        self.client.force_login(self.ana)
        self.assertRedirects(
            self.client.get(reverse("admin:prestamos_prestamo_changelist")),
            reverse("admin:login") + "?next=/admin/prestamos/prestamo/",
        )

    def test_encargada_administra_prestamos_con_permisos_acotados(self):
        self.client.force_login(self.encargada)
        alta = reverse("admin:prestamos_prestamo_add")
        datos = {
            "lector": self.bruno.pk,
            "titulo": "Cuaderno del bosque",
            "fecha_prestamo": "2026-05-10",
            "fecha_devolucion": "2026-05-12",
        }
        self.assertEqual(self.client.post(alta, datos).status_code, 302)
        prestamo = Prestamo.objects.get(titulo=datos["titulo"])
        self.assertEqual(prestamo.lector, self.bruno)

        editar = reverse("admin:prestamos_prestamo_change", args=[prestamo.pk])
        datos["fecha_devolucion"] = "2026-05-19"
        self.assertEqual(self.client.post(editar, datos).status_code, 302)
        prestamo.refresh_from_db()
        self.assertEqual(prestamo.fecha_devolucion, date(2026, 5, 19))
        self.assertEqual(self.client.get(reverse("admin:auth_user_changelist")).status_code, 403)
        borrar = reverse("admin:prestamos_prestamo_delete", args=[prestamo.pk])
        self.assertEqual(self.client.get(borrar).status_code, 403)

        self.client.force_login(self.bruno)
        self.assertContains(self.client.get(reverse("mis_prestamos")), "Cuaderno del bosque")
        self.client.force_login(self.ana)
        self.assertNotContains(self.client.get(reverse("mis_prestamos")), "Cuaderno del bosque")

    def test_panel_rechaza_fecha_devolucion_anterior(self):
        self.client.force_login(self.encargada)
        respuesta = self.client.post(reverse("admin:prestamos_prestamo_add"), {
            "lector": self.ana.pk,
            "titulo": "El jardín",
            "fecha_prestamo": "2026-05-10",
            "fecha_devolucion": "2026-05-09",
        })
        self.assertContains(respuesta, "La devolución no puede ser anterior al préstamo.")
        self.assertFalse(Prestamo.objects.filter(titulo="El jardín").exists())

    def test_ingreso_y_cierre_de_sesion(self):
        self.assertRedirects(
            self.client.post(reverse("ingresar"), {"username": "ana", "password": CLAVE_DEMO}),
            reverse("mis_prestamos"),
        )
        self.assertEqual(self.client.get(reverse("salir")).status_code, 405)
        self.assertRedirects(self.client.post(reverse("salir")), reverse("ingresar"))
        self.assertEqual(self.client.get(reverse("mis_prestamos")).status_code, 302)

    def test_preparar_demo_puede_repetirse(self):
        call_command("preparar_demo", stdout=StringIO())
        self.assertEqual(Prestamo.objects.count(), 3)
        self.assertEqual(get_user_model().objects.count(), 3)
