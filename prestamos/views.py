from io import BytesIO

from django.contrib.auth.decorators import login_required
from django.http import FileResponse
from django.shortcuts import render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe
from openpyxl import Workbook

from .models import Prestamo


def prestamos_del_lector(lector):
    return Prestamo.objects.filter(lector=lector).order_by("fecha_devolucion", "titulo")


@login_required
def mis_prestamos(request):
    prestamos = prestamos_del_lector(request.user)
    return render(request, "prestamos/mis_prestamos.html", {"prestamos": prestamos})


@never_cache
@login_required
@require_safe
def exportar_prestamos(request):
    libro = Workbook()
    hoja = libro.active
    hoja.title = "Préstamos"
    hoja.append(["Libro", "Fecha de préstamo", "Devolución prevista"])
    hoja.column_dimensions["A"].width = 36
    hoja.column_dimensions["B"].width = 22
    hoja.column_dimensions["C"].width = 22

    for fila, prestamo in enumerate(prestamos_del_lector(request.user), start=2):
        hoja.append([prestamo.titulo, prestamo.fecha_prestamo, prestamo.fecha_devolucion])
        # Un título que comienza con = también debe quedar como texto.
        hoja.cell(fila, 1).data_type = "s"
        hoja.cell(fila, 2).number_format = "dd/mm/yyyy"
        hoja.cell(fila, 3).number_format = "dd/mm/yyyy"

    archivo = BytesIO()
    libro.save(archivo)
    archivo.seek(0)
    return FileResponse(
        archivo,
        as_attachment=True,
        filename="mis_prestamos.xlsx",
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
