from rest_framework import serializers

from .models import Cliente, Garcom, Mesa, Reserva


class MesaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Mesa
        fields = ["id", "numero", "capacidade", "area", "ativa"]
        read_only_fields = ["id"]

    def validate_numero(self, value):
        if value < 1:
            raise serializers.ValidationError(
                "O número da mesa deve ser maior ou igual a 1."
            )
        return value

    def validate_capacidade(self, value):
        if value < 1 or value > 20:
            raise serializers.ValidationError(
                "A capacidade da mesa deve estar entre 1 e 20 lugares."
            )
        return value


class ClienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cliente
        fields = ["id", "nome", "telefone", "email", "observacoes"]
        read_only_fields = ["id"]

    def validate_nome(self, value):
        nome_limpo = value.strip()
        if len(nome_limpo) < 2:
            raise serializers.ValidationError(
                "O nome do cliente deve ter pelo menos 2 caracteres."
            )
        return nome_limpo

    def validate_telefone(self, value):
        telefone_limpo = value.strip()
        apenas_digitos = "".join(ch for ch in telefone_limpo if ch.isdigit())
        if len(apenas_digitos) < 8 or len(telefone_limpo) > 15:
            raise serializers.ValidationError(
                "Informe um telefone válido (mínimo 8 dígitos e máximo 15 caracteres)."
            )
        return telefone_limpo


class GarcomSerializer(serializers.ModelSerializer):
    class Meta:
        model = Garcom
        fields = ["id", "nome", "matricula", "telefone", "turno"]
        read_only_fields = ["id"]

    def validate_nome(self, value):
        nome_limpo = value.strip()
        if len(nome_limpo) < 2:
            raise serializers.ValidationError(
                "O nome do garçom deve ter pelo menos 2 caracteres."
            )
        return nome_limpo

    def validate_matricula(self, value):
        matricula_limpa = value.strip()
        if len(matricula_limpa) < 2:
            raise serializers.ValidationError(
                "A matrícula deve ter pelo menos 2 caracteres."
            )
        return matricula_limpa

    def validate_telefone(self, value):
        telefone_limpo = value.strip()
        apenas_digitos = "".join(ch for ch in telefone_limpo if ch.isdigit())
        if len(apenas_digitos) < 8 or len(telefone_limpo) > 15:
            raise serializers.ValidationError(
                "Informe um telefone válido (mínimo 8 dígitos e máximo 15 caracteres)."
            )
        return telefone_limpo


class ReservaSerializer(serializers.ModelSerializer):
    mesa = serializers.PrimaryKeyRelatedField(
        queryset=Mesa.objects.all(),
        error_messages={
            "required": "O campo mesa é obrigatório.",
            "null": "O campo mesa não pode ser nulo.",
            "does_not_exist": "Mesa com ID {pk_value} não encontrada.",
            "incorrect_type": "Informe um ID numérico válido para a mesa.",
        },
    )
    cliente = serializers.PrimaryKeyRelatedField(
        queryset=Cliente.objects.all(),
        error_messages={
            "required": "O campo cliente é obrigatório.",
            "null": "O campo cliente não pode ser nulo.",
            "does_not_exist": "Cliente com ID {pk_value} não encontrado.",
            "incorrect_type": "Informe um ID numérico válido para o cliente.",
        },
    )
    garcom = serializers.PrimaryKeyRelatedField(
        queryset=Garcom.objects.all(),
        required=False,
        allow_null=True,
        error_messages={
            "does_not_exist": "Garçom com ID {pk_value} não encontrado.",
            "incorrect_type": "Informe um ID numérico válido para o garçom.",
        },
    )

    mesa_numero = serializers.IntegerField(source="mesa.numero", read_only=True)
    cliente_nome = serializers.CharField(source="cliente.nome", read_only=True)
    garcom_nome = serializers.CharField(
        source="garcom.nome", read_only=True, default=None
    )

    class Meta:
        model = Reserva
        fields = [
            "id",
            "mesa",
            "mesa_numero",
            "cliente",
            "cliente_nome",
            "garcom",
            "garcom_nome",
            "numero_pessoas",
            "data_hora",
            "status",
            "observacoes",
            "criado_em",
            "atualizado_em",
        ]
        read_only_fields = [
            "id",
            "mesa_numero",
            "cliente_nome",
            "garcom_nome",
            "criado_em",
            "atualizado_em",
        ]
        validators = []

    def validate_numero_pessoas(self, value):
        if value < 1 or value > 12:
            raise serializers.ValidationError(
                "O número de pessoas deve estar entre 1 e 12."
            )
        return value

    def validate(self, attrs):
        mesa = attrs.get("mesa", getattr(self.instance, "mesa", None))
        data_hora = attrs.get("data_hora", getattr(self.instance, "data_hora", None))
        numero_pessoas = attrs.get(
            "numero_pessoas", getattr(self.instance, "numero_pessoas", None)
        )

        if mesa is not None:
            if not mesa.ativa:
                raise serializers.ValidationError(
                    {"mesa": "Esta mesa está inativa e não pode receber reservas."}
                )
            if numero_pessoas is not None and numero_pessoas > mesa.capacidade:
                raise serializers.ValidationError(
                    {
                        "numero_pessoas": (
                            f"O número de pessoas ({numero_pessoas}) excede a "
                            f"capacidade da Mesa {mesa.numero} ({mesa.capacidade} lugares)."
                        )
                    }
                )

        if mesa is not None and data_hora is not None:
            conflito = Reserva.objects.filter(mesa=mesa, data_hora=data_hora)
            if self.instance is not None:
                conflito = conflito.exclude(pk=self.instance.pk)

            if conflito.exists():
                raise serializers.ValidationError(
                    "Já existe uma reserva cadastrada para esta mesa neste mesmo horário."
                )

        return attrs
