from rest_framework import serializers

from .models import Reserva


class ReservaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reserva
        fields = [
            "id",
            "cliente_nome",
            "telefone",
            "numero_pessoas",
            "data_hora",
            "mesa",
            "status",
            "observacoes",
            "criado_em",
            "atualizado_em",
        ]
        read_only_fields = ["id", "criado_em", "atualizado_em"]

    def validate_cliente_nome(self, value):
        nome_limpo = value.strip()
        if len(nome_limpo) < 2:
            raise serializers.ValidationError(
                "O nome do cliente deve ter pelo menos 2 caracteres."
            )
        return nome_limpo

    def validate_numero_pessoas(self, value):
        if value < 1 or value > 12:
            raise serializers.ValidationError(
                "O número de pessoas deve estar entre 1 e 12."
            )
        return value

    def validate_mesa(self, value):
        if value < 1:
            raise serializers.ValidationError(
                "O número da mesa deve ser maior ou igual a 1."
            )
        return value

    def validate(self, attrs):
        mesa = attrs.get("mesa", getattr(self.instance, "mesa", None))
        data_hora = attrs.get("data_hora", getattr(self.instance, "data_hora", None))
        status_atual = attrs.get(
            "status",
            getattr(self.instance, "status", Reserva.STATUS_CONFIRMADA),
        )

        if (
            mesa is not None
            and data_hora is not None
            and status_atual != Reserva.STATUS_CANCELADA
        ):
            conflito = Reserva.objects.filter(
                mesa=mesa,
                data_hora=data_hora,
            ).exclude(status=Reserva.STATUS_CANCELADA)

            if self.instance is not None:
                conflito = conflito.exclude(pk=self.instance.pk)

            if conflito.exists():
                raise serializers.ValidationError(
                    "Já existe uma reserva ativa para esta mesa neste mesmo horário."
                )

        return attrs
