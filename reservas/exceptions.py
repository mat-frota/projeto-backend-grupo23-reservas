from django.db.models.deletion import ProtectedError
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    """
    Converte erros de integridade ProtectedError (on_delete=models.PROTECT)
    em status HTTP 409 Conflict com mensagem clara em portugues.
    """
    if isinstance(exc, ProtectedError):
        return Response(
            {
                "erro": (
                    "Não é possível excluir este registro porque ele está em uso "
                    "por uma ou mais reservas vinculadas."
                )
            },
            status=status.HTTP_409_CONFLICT,
        )

    return exception_handler(exc, context)
