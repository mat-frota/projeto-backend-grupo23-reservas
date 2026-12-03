from django.db import models


class Reserva(models.Model):
    STATUS_CONFIRMADA = "confirmada"
    STATUS_CONCLUIDA = "concluida"
    STATUS_CANCELADA = "cancelada"

    STATUS_CHOICES = [
        (STATUS_CONFIRMADA, "Confirmada"),
        (STATUS_CONCLUIDA, "Concluída"),
        (STATUS_CANCELADA, "Cancelada"),
    ]

    cliente_nome = models.CharField(
        max_length=120,
        verbose_name="Nome do cliente",
    )
    telefone = models.CharField(
        max_length=20,
        verbose_name="Telefone",
    )
    numero_pessoas = models.IntegerField(
        verbose_name="Número de pessoas",
    )
    data_hora = models.DateTimeField(
        verbose_name="Data e hora da reserva",
    )
    mesa = models.IntegerField(
        verbose_name="Número da mesa",
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_CONFIRMADA,
        verbose_name="Status",
    )
    observacoes = models.TextField(
        blank=True,
        default="",
        verbose_name="Observações",
    )
    criado_em = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Criado em",
    )
    atualizado_em = models.DateTimeField(
        auto_now=True,
        verbose_name="Atualizado em",
    )

    class Meta:
        ordering = ["data_hora", "mesa"]
        verbose_name = "Reserva"
        verbose_name_plural = "Reservas"

    def __str__(self):
        return (
            f"Mesa {self.mesa} - {self.cliente_nome} "
            f"({self.data_hora:%d/%m/%Y %H:%M}) [{self.status}]"
        )
