from django.contrib import admin

from .models import Cliente, Garcom, Mesa, Reserva


class ReservaInline(admin.TabularInline):
    model = Reserva
    extra = 0
    fields = ("id", "mesa", "cliente", "garcom", "numero_pessoas", "data_hora", "status")
    readonly_fields = ("id",)
    show_change_link = True


@admin.register(Mesa)
class MesaAdmin(admin.ModelAdmin):
    list_display = ("id", "numero", "capacidade", "area", "ativa")
    list_filter = ("area", "ativa", "capacidade")
    search_fields = ("numero",)
    ordering = ("numero",)
    inlines = [ReservaInline]


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ("id", "nome", "telefone", "email")
    list_filter = ("nome",)
    search_fields = ("nome", "telefone", "email", "observacoes")
    ordering = ("nome",)
    inlines = [ReservaInline]


@admin.register(Garcom)
class GarcomAdmin(admin.ModelAdmin):
    list_display = ("id", "nome", "matricula", "telefone", "turno")
    list_filter = ("turno",)
    search_fields = ("nome", "matricula", "telefone")
    ordering = ("nome",)
    inlines = [ReservaInline]


@admin.register(Reserva)
class ReservaAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "cliente",
        "mesa",
        "garcom",
        "numero_pessoas",
        "data_hora",
        "status",
        "criado_em",
    )
    list_filter = ("status", "mesa__area", "mesa", "garcom", "data_hora")
    search_fields = (
        "cliente__nome",
        "cliente__telefone",
        "garcom__nome",
        "observacoes",
    )
    ordering = ("data_hora", "mesa")
    readonly_fields = ("criado_em", "atualizado_em")
