from django.contrib import admin

from .models import Prestamo


@admin.register(Prestamo)
class PrestamoAdmin(admin.ModelAdmin):
    list_display = ("titulo", "lector", "fecha_prestamo", "fecha_devolucion")
    list_filter = ("lector",)
    search_fields = ("titulo", "lector__username")
