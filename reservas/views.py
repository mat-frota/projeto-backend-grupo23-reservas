from datetime import datetime, time

from django.db.models import Count, Sum
from django.utils import timezone
from django.utils.dateparse import parse_date
from rest_framework import filters, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Reserva
from .serializers import ReservaSerializer


class ReservaViewSet(viewsets.ModelViewSet):
    """
    CRUD completo de Reservas de Mesa com filtros (?data= e ?status=),
    busca textual (?search=), ordenação (?ordering=) e ação confirmar_chegada.
    """

    queryset = Reserva.objects.all()
    serializer_class = ReservaSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["cliente_nome", "telefone", "observacoes"]
    ordering_fields = ["data_hora", "numero_pessoas", "mesa", "status", "criado_em"]
    ordering = ["data_hora", "mesa"]

    def get_queryset(self):
        queryset = super().get_queryset()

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
        """
        Regra de negócio: confirma a chegada do cliente marcando a reserva como
        'concluida'. Caso a reserva esteja 'cancelada', retorna 400 Bad Request.
        """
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
    Rota auxiliar implementada com APIView para demonstrar o segundo estilo
    de construção de endpoints no Django REST Framework.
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

        dados = {
            "total_reservas": Reserva.objects.count(),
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
        }
        return Response(dados, status=status.HTTP_200_OK)
