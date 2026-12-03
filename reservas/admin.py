from django.contrib import admin

from .models import Reserva


@admin.register(Reserva)
class ReservaAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "cliente_nome",
        "telefone",
        "mesa",
        "numero_pessoas",
        "data_hora",
        "status",
        "criado_em",
    )
    list_filter = ("status", "mesa", "data_hora")
    search_fields = ("cliente_nome", "telefone", "observacoes")
    ordering = ("data_hora", "mesa")
    readonly_fields = ("criado_em", "atualizado_em")
