from datetime import datetime

from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Reserva


class ReservaAPITestCase(APITestCase):
    def setUp(self):
        self.url_lista = reverse("reserva-list")
        self.url_resumo = reverse("reserva-resumo")

        self.horario_1 = timezone.make_aware(datetime(2026, 12, 15, 20, 0, 0))
        self.horario_2 = timezone.make_aware(datetime(2026, 12, 16, 21, 0, 0))

        self.reserva_1 = Reserva.objects.create(
            cliente_nome="Carlos Alexandre",
            telefone="(85) 99999-1111",
            numero_pessoas=4,
            data_hora=self.horario_1,
            mesa=5,
            status=Reserva.STATUS_CONFIRMADA,
            observacoes="Mesa próxima à janela",
        )
        self.reserva_2 = Reserva.objects.create(
            cliente_nome="Mateus Frota",
            telefone="(85) 99999-2222",
            numero_pessoas=2,
            data_hora=self.horario_2,
            mesa=3,
            status=Reserva.STATUS_CANCELADA,
            observacoes="Cliente desmarcou por telefone",
        )

    def test_listar_reservas_get_200(self):
        response = self.client.get(self.url_lista)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 2)
        self.assertEqual(len(response.data["results"]), 2)

    def test_criar_reserva_post_201(self):
        payload = {
            "cliente_nome": "Gabriel Sousa",
            "telefone": "(85) 99999-3333",
            "numero_pessoas": 6,
            "data_hora": "2026-12-15T19:00:00-03:00",
            "mesa": 8,
            "observacoes": "Aniversário",
        }
        response = self.client.post(self.url_lista, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["status"], Reserva.STATUS_CONFIRMADA)
        self.assertEqual(Reserva.objects.count(), 3)

    def test_detalhar_reserva_get_200_e_404(self):
        url_detalhe = reverse("reserva-detail", args=[self.reserva_1.id])
        response = self.client.get(url_detalhe)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["cliente_nome"], "Carlos Alexandre")

        url_inexistente = reverse("reserva-detail", args=[9999])
        response_404 = self.client.get(url_inexistente)
        self.assertEqual(response_404.status_code, status.HTTP_404_NOT_FOUND)

    def test_substituir_reserva_put_200(self):
        url_detalhe = reverse("reserva-detail", args=[self.reserva_1.id])
        payload = {
            "cliente_nome": "Carlos Alexandre Santos",
            "telefone": "(85) 98888-1111",
            "numero_pessoas": 5,
            "data_hora": "2026-12-15T20:00:00-03:00",
            "mesa": 5,
            "status": "confirmada",
            "observacoes": "Atualizado via PUT",
        }
        response = self.client.put(url_detalhe, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["numero_pessoas"], 5)
        self.assertEqual(response.data["observacoes"], "Atualizado via PUT")

    def test_alterar_parcialmente_patch_200(self):
        url_detalhe = reverse("reserva-detail", args=[self.reserva_1.id])
        response = self.client.patch(
            url_detalhe, {"numero_pessoas": 8}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["numero_pessoas"], 8)

    def test_remover_reserva_delete_204(self):
        url_detalhe = reverse("reserva-detail", args=[self.reserva_2.id])
        response = self.client.delete(url_detalhe)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Reserva.objects.filter(id=self.reserva_2.id).exists())

    def test_verbo_nao_permitido_405(self):
        response_delete_lista = self.client.delete(self.url_lista)
        self.assertEqual(
            response_delete_lista.status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )

        response_post_resumo = self.client.post(self.url_resumo, {}, format="json")
        self.assertEqual(
            response_post_resumo.status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )

    def test_validacao_numero_pessoas_entre_1_e_12_400(self):
        payload_invalido = {
            "cliente_nome": "Pedro Rafael",
            "telefone": "(85) 99999-4444",
            "numero_pessoas": 15,
            "data_hora": "2026-12-17T20:00:00-03:00",
            "mesa": 2,
        }
        response = self.client.post(self.url_lista, payload_invalido, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("numero_pessoas", response.data)

        payload_zero = {**payload_invalido, "numero_pessoas": 0}
        response_zero = self.client.post(self.url_lista, payload_zero, format="json")
        self.assertEqual(response_zero.status_code, status.HTTP_400_BAD_REQUEST)

    def test_validacao_conflito_mesma_mesa_e_data_hora_400(self):
        payload_conflito = {
            "cliente_nome": "Arthur Almeida",
            "telefone": "(85) 99999-5555",
            "numero_pessoas": 3,
            "data_hora": "2026-12-15T20:00:00-03:00",
            "mesa": 5,
        }
        response = self.client.post(self.url_lista, payload_conflito, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("non_field_errors", response.data)

        # Mesa 3 em horario_2 estava cancelada, portanto deve permitir nova reserva
        payload_mesa_liberada = {
            "cliente_nome": "Arthur Almeida",
            "telefone": "(85) 99999-5555",
            "numero_pessoas": 2,
            "data_hora": "2026-12-16T21:00:00-03:00",
            "mesa": 3,
        }
        response_livre = self.client.post(
            self.url_lista, payload_mesa_liberada, format="json"
        )
        self.assertEqual(response_livre.status_code, status.HTTP_201_CREATED)

    def test_filtros_por_data_e_status(self):
        resp_status = self.client.get(f"{self.url_lista}?status=confirmada")
        self.assertEqual(resp_status.status_code, status.HTTP_200_OK)
        self.assertEqual(resp_status.data["count"], 1)
        self.assertEqual(
            resp_status.data["results"][0]["id"], self.reserva_1.id
        )

        resp_data = self.client.get(f"{self.url_lista}?data=2026-12-15")
        self.assertEqual(resp_data.status_code, status.HTTP_200_OK)
        self.assertEqual(resp_data.data["count"], 1)

        resp_data_invalida = self.client.get(f"{self.url_lista}?data=data-errada")
        self.assertEqual(resp_data_invalida.status_code, status.HTTP_400_BAD_REQUEST)

    def test_busca_e_ordenacao_pontos_extras(self):
        resp_busca = self.client.get(f"{self.url_lista}?search=Carlos")
        self.assertEqual(resp_busca.status_code, status.HTTP_200_OK)
        self.assertEqual(resp_busca.data["count"], 1)

        resp_ordem = self.client.get(f"{self.url_lista}?ordering=numero_pessoas")
        self.assertEqual(resp_ordem.status_code, status.HTTP_200_OK)
        self.assertEqual(
            resp_ordem.data["results"][0]["id"], self.reserva_2.id
        )

    def test_acao_confirmar_chegada_sucesso_e_reserva_cancelada_400(self):
        url_confirmar_1 = reverse(
            "reserva-confirmar-chegada", args=[self.reserva_1.id]
        )
        resp_ok = self.client.post(url_confirmar_1)
        self.assertEqual(resp_ok.status_code, status.HTTP_200_OK)
        self.assertEqual(resp_ok.data["status"], Reserva.STATUS_CONCLUIDA)

        url_confirmar_cancelada = reverse(
            "reserva-confirmar-chegada", args=[self.reserva_2.id]
        )
        resp_erro = self.client.post(url_confirmar_cancelada)
        self.assertEqual(resp_erro.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("erro", resp_erro.data)

    def test_rota_auxiliar_resumo_apiview_200(self):
        response = self.client.get(self.url_resumo)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["total_reservas"], 2)
        self.assertEqual(response.data["por_status"]["confirmada"], 1)
        self.assertEqual(response.data["por_status"]["cancelada"], 1)
        self.assertEqual(response.data["total_pessoas_confirmadas"], 4)
