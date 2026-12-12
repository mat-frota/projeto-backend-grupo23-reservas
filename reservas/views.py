from datetime import datetime, time

from django.db.models import Count, Sum
from django.db.models.deletion import ProtectedError
from django.utils import timezone
from django.utils.dateparse import parse_date
from rest_framework import filters, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Cliente, Garcom, Mesa, Reserva
from .serializers import (
    ClienteSerializer,
    GarcomSerializer,
    MesaSerializer,
    ReservaSerializer,
)


class ProtectedDeleteMixin:
    """
    Captura ProtectedError ao tentar excluir registros pais vinculados por
    ForeignKey com on_delete=models.PROTECT, devolvendo HTTP 409 Conflict.
    """

    mensagem_conflito_exclusao = (
        "Não é possível excluir este registro pois existem reservas vinculadas a ele."
    )

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        try:
            self.perform_destroy(instance)
        except ProtectedError:
            return Response(
                {"erro": self.mensagem_conflito_exclusao},
                status=status.HTTP_409_CONFLICT,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)


class MesaViewSet(ProtectedDeleteMixin, viewsets.ModelViewSet):
    queryset = Mesa.objects.all()
    serializer_class = MesaSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["numero", "area"]
    ordering_fields = ["numero", "capacidade", "area", "ativa"]
    ordering = ["numero"]
    mensagem_conflito_exclusao = (
        "Não é possível excluir esta mesa pois existem reservas vinculadas a ela."
    )

    def get_queryset(self):
        queryset = super().get_queryset()
        area = self.request.query_params.get("area")
        if area:
            queryset = queryset.filter(area=area)

        ativa = self.request.query_params.get("ativa")
        if ativa is not None:
            if ativa.lower() in ("true", "1"):
                queryset = queryset.filter(ativa=True)
            elif ativa.lower() in ("false", "0"):
                queryset = queryset.filter(ativa=False)
        return queryset


class ClienteViewSet(ProtectedDeleteMixin, viewsets.ModelViewSet):
    queryset = Cliente.objects.all()
    serializer_class = ClienteSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["nome", "telefone", "email", "observacoes"]
    ordering_fields = ["nome", "id"]
    ordering = ["nome"]
    mensagem_conflito_exclusao = (
        "Não é possível excluir este cliente pois existem reservas vinculadas ao seu histórico."
    )


class GarcomViewSet(ProtectedDeleteMixin, viewsets.ModelViewSet):
    queryset = Garcom.objects.all()
    serializer_class = GarcomSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["nome", "matricula", "telefone"]
    ordering_fields = ["nome", "matricula", "turno"]
    ordering = ["nome"]

    def get_queryset(self):
        queryset = super().get_queryset()
        turno = self.request.query_params.get("turno")
        if turno:
            queryset = queryset.filter(turno=turno)
        return queryset


class ReservaViewSet(viewsets.ModelViewSet):
    """
    CRUD completo de Reservas ligado a Mesa, Cliente e Garcom, com filtros
    por relacionamento (?mesa=, ?cliente=, ?garcom=), por data/status
    (?data=, ?status=) e acao extra confirmar_chegada.
    """

    queryset = Reserva.objects.select_related("mesa", "cliente", "garcom").all()
    serializer_class = ReservaSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = [
        "cliente__nome",
        "cliente__telefone",
        "garcom__nome",
        "observacoes",
    ]
    ordering_fields = ["data_hora", "numero_pessoas", "mesa", "status", "criado_em"]
    ordering = ["data_hora", "mesa"]

    def _filtrar_id_relacao(self, queryset, nome_param, campo_filtro):
        valor = self.request.query_params.get(nome_param)
        if valor is not None and valor != "":
            if not valor.isdigit():
                raise ValidationError(
                    {nome_param: f"O filtro '{nome_param}' deve receber um ID numérico."}
                )
            queryset = queryset.filter(**{campo_filtro: int(valor)})
        return queryset

    def get_queryset(self):
        queryset = super().get_queryset()

        queryset = self._filtrar_id_relacao(queryset, "mesa", "mesa_id")
        queryset = self._filtrar_id_relacao(queryset, "cliente", "cliente_id")
        queryset = self._filtrar_id_relacao(queryset, "garcom", "garcom_id")

        status_param = self.request.query_params.get("status")
        if status_param:
            status_validos = {
                Reserva.STATUS_CONFIRMADA,
                Reserva.STATUS_CONCLUIDA,
                Reserva.STATUS_CANCELADA,
            }
            if status_param not in status_validos:
                raise ValidationError(
                    {
                        "status": (
                            "Status inválido. Valores permitidos: "
                            "confirmada, concluida, cancelada."
                        )
                    }
                )
            queryset = queryset.filter(status=status_param)

        data_param = self.request.query_params.get("data")
        if data_param:
            data_convertida = parse_date(data_param)
            if data_convertida is None:
                raise ValidationError(
                    {
                        "data": (
                            "Formato de data inválido. "
                            "Utilize o padrão AAAA-MM-DD (ex.: 2026-12-15)."
                        )
                    }
                )
            inicio_dia = timezone.make_aware(
                datetime.combine(data_convertida, time.min)
            )
            fim_dia = timezone.make_aware(
                datetime.combine(data_convertida, time.max)
            )
            queryset = queryset.filter(data_hora__range=(inicio_dia, fim_dia))

        return queryset

    @action(detail=True, methods=["post"], url_path="confirmar_chegada")
    def confirmar_chegada(self, request, pk=None):
        reserva = self.get_object()

        if reserva.status == Reserva.STATUS_CANCELADA:
            return Response(
                {
                    "erro": "Não é possível confirmar a chegada de uma reserva cancelada."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        if reserva.status == Reserva.STATUS_CONCLUIDA:
            return Response(
                {
                    "erro": "A chegada desta reserva já foi confirmada anteriormente."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        reserva.status = Reserva.STATUS_CONCLUIDA
        reserva.save(update_fields=["status", "atualizado_em"])

        serializer = self.get_serializer(reserva)
        return Response(serializer.data, status=status.HTTP_200_OK)


class ResumoReservasAPIView(APIView):
    """
    Rota auxiliar com APIView contendo consultas agregadas com annotate,
    Count e Sum por status, por area da mesa e por garcom (Ponto Extra 4.5).
    """

    def get(self, request):
        contagem_por_status = dict(
            Reserva.objects.values_list("status").annotate(total=Count("id"))
        )
        total_pessoas_confirmadas = (
            Reserva.objects.filter(status=Reserva.STATUS_CONFIRMADA).aggregate(
                total=Sum("numero_pessoas")
            )["total"]
            or 0
        )

        por_area = list(
            Reserva.objects.values("mesa__area")
            .annotate(
                total_reservas=Count("id"),
                total_pessoas=Sum("numero_pessoas"),
            )
            .order_by("mesa__area")
        )
        resumo_por_area = [
            {
                "area": item["mesa__area"],
                "total_reservas": item["total_reservas"],
                "total_pessoas": item["total_pessoas"] or 0,
            }
            for item in por_area
        ]

        por_garcom = list(
            Garcom.objects.annotate(total_reservas=Count("reservas"))
            .values("id", "nome", "turno", "total_reservas")
            .order_by("-total_reservas", "nome")
        )

        dados = {
            "total_reservas": Reserva.objects.count(),
            "total_mesas": Mesa.objects.count(),
            "total_clientes": Cliente.objects.count(),
            "total_garcons": Garcom.objects.count(),
            "por_status": {
                Reserva.STATUS_CONFIRMADA: contagem_por_status.get(
                    Reserva.STATUS_CONFIRMADA, 0
                ),
                Reserva.STATUS_CONCLUIDA: contagem_por_status.get(
                    Reserva.STATUS_CONCLUIDA, 0
                ),
                Reserva.STATUS_CANCELADA: contagem_por_status.get(
                    Reserva.STATUS_CANCELADA, 0
                ),
            },
            "total_pessoas_confirmadas": total_pessoas_confirmadas,
            "por_area": resumo_por_area,
            "por_garcom": por_garcom,
        }
        return Response(dados, status=status.HTTP_200_OK)
