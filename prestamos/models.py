from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class Prestamo(models.Model):
    lector = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        verbose_name="Lector",
    )
    titulo = models.CharField("Título del libro", max_length=150)
    fecha_prestamo = models.DateField("Fecha de préstamo")
    fecha_devolucion = models.DateField("Fecha prevista de devolución")

    class Meta:
        verbose_name = "préstamo"
        verbose_name_plural = "préstamos"

    def clean(self):
        if self.fecha_prestamo and self.fecha_devolucion:
            if self.fecha_devolucion < self.fecha_prestamo:
                raise ValidationError({
                    "fecha_devolucion": "La devolución no puede ser anterior al préstamo.",
                })

    def __str__(self):
        return self.titulo
