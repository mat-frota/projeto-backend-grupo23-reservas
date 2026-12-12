from django.db import models


class Mesa(models.Model):
    AREA_SALAO = "salao"
    AREA_VARANDA = "varanda"
    AREA_RESERVADO = "reservado"

    AREA_CHOICES = [
        (AREA_SALAO, "Salão"),
        (AREA_VARANDA, "Varanda"),
        (AREA_RESERVADO, "Reservado"),
    ]

    numero = models.PositiveIntegerField(
        unique=True,
        verbose_name="Número da mesa",
    )
    capacidade = models.PositiveIntegerField(
        verbose_name="Capacidade de lugares",
    )
    area = models.CharField(
        max_length=20,
        choices=AREA_CHOICES,
        default=AREA_SALAO,
        verbose_name="Área do restaurante",
    )
    ativa = models.BooleanField(
        default=True,
        verbose_name="Mesa ativa",
    )

    class Meta:
        ordering = ["numero"]
        verbose_name = "Mesa"
        verbose_name_plural = "Mesas"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(capacidade__gte=1) & models.Q(capacidade__lte=20),
                name="chk_mesa_capacidade_1_a_20",
            ),
        ]

    def __str__(self):
        return f"Mesa {self.numero} ({self.area} - {self.capacidade} lugares)"


class Cliente(models.Model):
    nome = models.CharField(
        max_length=120,
        verbose_name="Nome do cliente",
    )
    telefone = models.CharField(
        max_length=15,
        unique=True,
        verbose_name="Telefone",
    )
    email = models.EmailField(
        blank=True,
        default="",
        verbose_name="E-mail",
    )
    observacoes = models.TextField(
        blank=True,
        default="",
        verbose_name="Observações",
    )

    class Meta:
        ordering = ["nome"]
        verbose_name = "Cliente"
        verbose_name_plural = "Clientes"

    def __str__(self):
        return f"{self.nome} ({self.telefone})"


class Garcom(models.Model):
    TURNO_ALMOCO = "almoco"
    TURNO_JANTAR = "jantar"

    TURNO_CHOICES = [
        (TURNO_ALMOCO, "Almoço"),
        (TURNO_JANTAR, "Jantar"),
    ]

    nome = models.CharField(
        max_length=120,
        verbose_name="Nome do garçom",
    )
    matricula = models.CharField(
        max_length=20,
        unique=True,
        verbose_name="Matrícula",
    )
    telefone = models.CharField(
        max_length=15,
        verbose_name="Telefone",
    )
    turno = models.CharField(
        max_length=20,
        choices=TURNO_CHOICES,
        verbose_name="Turno",
    )

    class Meta:
        ordering = ["nome"]
        verbose_name = "Garçom"
        verbose_name_plural = "Garçons"

    def __str__(self):
        return f"{self.nome} ({self.matricula} - {self.turno})"


class Reserva(models.Model):
    STATUS_CONFIRMADA = "confirmada"
    STATUS_CONCLUIDA = "concluida"
    STATUS_CANCELADA = "cancelada"

    STATUS_CHOICES = [
        (STATUS_CONFIRMADA, "Confirmada"),
        (STATUS_CONCLUIDA, "Concluída"),
        (STATUS_CANCELADA, "Cancelada"),
    ]

    mesa = models.ForeignKey(
        Mesa,
        on_delete=models.PROTECT,
        related_name="reservas",
        verbose_name="Mesa",
    )
    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.PROTECT,
        related_name="reservas",
        verbose_name="Cliente",
    )
    garcom = models.ForeignKey(
        Garcom,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reservas",
        verbose_name="Garçom responsável",
    )
    numero_pessoas = models.PositiveIntegerField(
        verbose_name="Número de pessoas",
    )
    data_hora = models.DateTimeField(
        db_index=True,
        verbose_name="Data e hora da reserva",
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_CONFIRMADA,
        db_index=True,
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
        indexes = [
            models.Index(
                fields=["mesa", "data_hora"],
                name="idx_reserva_mesa_data_hora",
            ),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["mesa", "data_hora"],
                name="unique_reserva_mesa_data_hora",
            ),
            models.CheckConstraint(
                condition=models.Q(numero_pessoas__gte=1)
                & models.Q(numero_pessoas__lte=12),
                name="chk_reserva_pessoas_1_a_12",
            ),
        ]

    def __str__(self):
        return (
            f"Mesa {self.mesa.numero} - {self.cliente.nome} "
            f"({self.data_hora:%d/%m/%Y %H:%M}) [{self.status}]"
        )
