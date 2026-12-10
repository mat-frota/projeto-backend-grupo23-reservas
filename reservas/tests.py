from datetime import datetime

from django.core.management import call_command
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Cliente, Garcom, Mesa, Reserva


class RestauranteEntrega2APITestCase(APITestCase):
    def setUp(self):
        self.url_mesas = reverse("mesa-list")
        self.url_clientes = reverse("cliente-list")
        self.url_garcons = reverse("garcom-list")
        self.url_reservas = reverse("reserva-list")
        self.url_resumo = reverse("reserva-resumo")

        self.mesa_1 = Mesa.objects.create(
            numero=5,
            capacidade=6,
            area=Mesa.AREA_VARANDA,
            ativa=True,
        )
        self.mesa_2 = Mesa.objects.create(
            numero=3,
            capacidade=4,
            area=Mesa.AREA_SALAO,
            ativa=True,
        )
        self.mesa_livre = Mesa.objects.create(
            numero=10,
            capacidade=12,
            area=Mesa.AREA_RESERVADO,
            ativa=True,
        )

        self.cliente_1 = Cliente.objects.create(
            nome="Carlos Alexandre",
            telefone="85999991111",
            email="carlos@restaurante.com",
            observacoes="Prefere varanda",
        )
        self.cliente_2 = Cliente.objects.create(
            nome="Mateus Frota",
            telefone="85999992222",
            email="mateus@restaurante.com",
        )
        self.cliente_sem_reserva = Cliente.objects.create(
            nome="Arthur Almeida",
            telefone="85999995555",
        )

        self.garcom_1 = Garcom.objects.create(
            nome="Pedro Rafael",
            matricula="GAR-101",
            telefone="85988881111",
            turno=Garcom.TURNO_JANTAR,
        )

        self.horario_1 = timezone.make_aware(datetime(2026, 12, 15, 20, 0, 0))
        self.horario_2 = timezone.make_aware(datetime(2026, 12, 16, 21, 0, 0))

        self.reserva_1 = Reserva.objects.create(
            mesa=self.mesa_1,
            cliente=self.cliente_1,
            garcom=self.garcom_1,
            numero_pessoas=4,
            data_hora=self.horario_1,
            status=Reserva.STATUS_CONFIRMADA,
            observacoes="Mesa próxima à janela",
        )
        self.reserva_2 = Reserva.objects.create(
            mesa=self.mesa_2,
            cliente=self.cliente_2,
            garcom=None,
            numero_pessoas=2,
            data_hora=self.horario_2,
            status=Reserva.STATUS_CANCELADA,
            observacoes="Cliente desmarcou por telefone",
        )

    # --- CRUD das 3 novas entidades ---

    def test_crud_mesa_e_unicidade_numero(self):
        resp_post = self.client.post(
            self.url_mesas,
            {"numero": 12, "capacidade": 8, "area": "salao", "ativa": True},
            format="json",
        )
        self.assertEqual(resp_post.status_code, status.HTTP_201_CREATED)

        resp_duplicada = self.client.post(
            self.url_mesas,
            {"numero": 12, "capacidade": 4, "area": "varanda", "ativa": True},
            format="json",
        )
        self.assertEqual(resp_duplicada.status_code, status.HTTP_400_BAD_REQUEST)

    def test_crud_cliente_e_unicidade_telefone(self):
        resp_post = self.client.post(
            self.url_clientes,
            {
                "nome": "Gabriel Sousa",
                "telefone": "85999993333",
                "email": "gabriel@restaurante.com",
            },
            format="json",
        )
        self.assertEqual(resp_post.status_code, status.HTTP_201_CREATED)

        resp_duplicado = self.client.post(
            self.url_clientes,
            {"nome": "Outro Cliente", "telefone": "85999993333"},
            format="json",
        )
        self.assertEqual(resp_duplicado.status_code, status.HTTP_400_BAD_REQUEST)

    def test_crud_garcom_e_unicidade_matricula(self):
        resp_post = self.client.post(
            self.url_garcons,
            {
                "nome": "João Garçom",
                "matricula": "GAR-202",
                "telefone": "85988882222",
                "turno": "almoco",
            },
            format="json",
        )
        self.assertEqual(resp_post.status_code, status.HTTP_201_CREATED)

        resp_duplicado = self.client.post(
            self.url_garcons,
            {
                "nome": "Outro Garçom",
                "matricula": "GAR-202",
                "telefone": "85988883333",
                "turno": "jantar",
            },
            format="json",
        )
        self.assertEqual(resp_duplicado.status_code, status.HTTP_400_BAD_REQUEST)

    # --- Integridade referencial: PROTECT -> 409 e SET_NULL -> 204 ---

    def test_excluir_mesa_em_uso_retorna_409_e_mesa_livre_retorna_204(self):
        url_mesa_em_uso = reverse("mesa-detail", args=[self.mesa_1.id])
        resp_409 = self.client.delete(url_mesa_em_uso)
        self.assertEqual(resp_409.status_code, status.HTTP_409_CONFLICT)
        self.assertIn("erro", resp_409.data)

        url_mesa_livre = reverse("mesa-detail", args=[self.mesa_livre.id])
        resp_204 = self.client.delete(url_mesa_livre)
        self.assertEqual(resp_204.status_code, status.HTTP_204_NO_CONTENT)

    def test_excluir_cliente_em_uso_retorna_409_e_cliente_livre_retorna_204(self):
        url_cliente_em_uso = reverse("cliente-detail", args=[self.cliente_1.id])
        resp_409 = self.client.delete(url_cliente_em_uso)
        self.assertEqual(resp_409.status_code, status.HTTP_409_CONFLICT)
        self.assertIn("erro", resp_409.data)

        url_cliente_livre = reverse(
            "cliente-detail", args=[self.cliente_sem_reserva.id]
        )
        resp_204 = self.client.delete(url_cliente_livre)
        self.assertEqual(resp_204.status_code, status.HTTP_204_NO_CONTENT)

    def test_excluir_garcom_em_uso_aplica_set_null_204(self):
        url_garcom = reverse("garcom-detail", args=[self.garcom_1.id])
        resp_204 = self.client.delete(url_garcom)
        self.assertEqual(resp_204.status_code, status.HTTP_204_NO_CONTENT)

        self.reserva_1.refresh_from_db()
        self.assertIsNone(self.reserva_1.garcom)

    # --- CRUD e FKs na Reserva (Entrega 1 + Entrega 2) ---

    def test_listar_reservas_get_200(self):
        response = self.client.get(self.url_reservas)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 2)

    def test_criar_reserva_com_fks_post_201_e_fk_inexistente_400(self):
        payload = {
            "mesa": self.mesa_livre.id,
            "cliente": self.cliente_1.id,
            "garcom": self.garcom_1.id,
            "numero_pessoas": 6,
            "data_hora": "2026-12-15T19:00:00-03:00",
            "observacoes": "Aniversário",
        }
        response = self.client.post(self.url_reservas, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["mesa"], self.mesa_livre.id)
        self.assertEqual(response.data["cliente"], self.cliente_1.id)

        payload_fk_inexistente = {**payload, "mesa": 9999}
        resp_400 = self.client.post(
            self.url_reservas, payload_fk_inexistente, format="json"
        )
        self.assertEqual(resp_400.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("mesa", resp_400.data)

    def test_detalhar_put_patch_delete_reserva(self):
        url_detalhe = reverse("reserva-detail", args=[self.reserva_1.id])

        resp_get = self.client.get(url_detalhe)
        self.assertEqual(resp_get.status_code, status.HTTP_200_OK)

        resp_404 = self.client.get(reverse("reserva-detail", args=[9999]))
        self.assertEqual(resp_404.status_code, status.HTTP_404_NOT_FOUND)

        payload_put = {
            "mesa": self.mesa_1.id,
            "cliente": self.cliente_1.id,
            "garcom": self.garcom_1.id,
            "numero_pessoas": 5,
            "data_hora": "2026-12-15T20:00:00-03:00",
            "status": "confirmada",
            "observacoes": "Atualizado via PUT",
        }
        resp_put = self.client.put(url_detalhe, payload_put, format="json")
        self.assertEqual(resp_put.status_code, status.HTTP_200_OK)
        self.assertEqual(resp_put.data["numero_pessoas"], 5)

        resp_patch = self.client.patch(
            url_detalhe, {"numero_pessoas": 6}, format="json"
        )
        self.assertEqual(resp_patch.status_code, status.HTTP_200_OK)
        self.assertEqual(resp_patch.data["numero_pessoas"], 6)

        url_del = reverse("reserva-detail", args=[self.reserva_2.id])
        resp_del = self.client.delete(url_del)
        self.assertEqual(resp_del.status_code, status.HTTP_204_NO_CONTENT)

    def test_validacoes_pessoas_capacidade_mesa_inativa_e_conflito_horario(self):
        # Acima de 12 pessoas
        resp_15 = self.client.post(
            self.url_reservas,
            {
                "mesa": self.mesa_livre.id,
                "cliente": self.cliente_1.id,
                "numero_pessoas": 15,
                "data_hora": "2026-12-18T20:00:00-03:00",
            },
            format="json",
        )
        self.assertEqual(resp_15.status_code, status.HTTP_400_BAD_REQUEST)

        # Acima da capacidade da mesa_2 (4 lugares)
        resp_cap = self.client.post(
            self.url_reservas,
            {
                "mesa": self.mesa_2.id,
                "cliente": self.cliente_1.id,
                "numero_pessoas": 6,
                "data_hora": "2026-12-18T20:00:00-03:00",
            },
            format="json",
        )
        self.assertEqual(resp_cap.status_code, status.HTTP_400_BAD_REQUEST)

        # Conflito de mesma mesa + data_hora
        resp_conflito = self.client.post(
            self.url_reservas,
            {
                "mesa": self.mesa_1.id,
                "cliente": self.cliente_2.id,
                "numero_pessoas": 2,
                "data_hora": "2026-12-15T20:00:00-03:00",
            },
            format="json",
        )
        self.assertEqual(resp_conflito.status_code, status.HTTP_400_BAD_REQUEST)

        # Mesa inativa
        self.mesa_livre.ativa = False
        self.mesa_livre.save()
        resp_inativa = self.client.post(
            self.url_reservas,
            {
                "mesa": self.mesa_livre.id,
                "cliente": self.cliente_1.id,
                "numero_pessoas": 4,
                "data_hora": "2026-12-19T20:00:00-03:00",
            },
            format="json",
        )
        self.assertEqual(resp_inativa.status_code, status.HTTP_400_BAD_REQUEST)

    def test_filtros_por_relacionamento_data_e_status(self):
        resp_mesa = self.client.get(f"{self.url_reservas}?mesa={self.mesa_1.id}")
        self.assertEqual(resp_mesa.status_code, status.HTTP_200_OK)
        self.assertEqual(resp_mesa.data["count"], 1)

        resp_cliente = self.client.get(
            f"{self.url_reservas}?cliente={self.cliente_2.id}"
        )
        self.assertEqual(resp_cliente.status_code, status.HTTP_200_OK)
        self.assertEqual(resp_cliente.data["count"], 1)

        resp_garcom = self.client.get(
            f"{self.url_reservas}?garcom={self.garcom_1.id}"
        )
        self.assertEqual(resp_garcom.status_code, status.HTTP_200_OK)
        self.assertEqual(resp_garcom.data["count"], 1)

        resp_data_status = self.client.get(
            f"{self.url_reservas}?data=2026-12-15&status=confirmada"
        )
        self.assertEqual(resp_data_status.status_code, status.HTTP_200_OK)
        self.assertEqual(resp_data_status.data["count"], 1)

    def test_confirmar_chegada_resumo_e_405(self):
        url_ok = reverse("reserva-confirmar-chegada", args=[self.reserva_1.id])
        resp_ok = self.client.post(url_ok)
        self.assertEqual(resp_ok.status_code, status.HTTP_200_OK)
        self.assertEqual(resp_ok.data["status"], Reserva.STATUS_CONCLUIDA)

        url_cancelada = reverse(
            "reserva-confirmar-chegada", args=[self.reserva_2.id]
        )
        resp_400 = self.client.post(url_cancelada)
        self.assertEqual(resp_400.status_code, status.HTTP_400_BAD_REQUEST)

        resp_resumo = self.client.get(self.url_resumo)
        self.assertEqual(resp_resumo.status_code, status.HTTP_200_OK)
        self.assertIn("por_area", resp_resumo.data)
        self.assertIn("por_garcom", resp_resumo.data)

        resp_405 = self.client.post(self.url_resumo, {}, format="json")
        self.assertEqual(resp_405.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

    def test_loaddata_fixture_dados_iniciais(self):
        Reserva.objects.all().delete()
        Mesa.objects.all().delete()
        Cliente.objects.all().delete()
        Garcom.objects.all().delete()

        call_command("loaddata", "dados_iniciais", verbosity=0)
        self.assertEqual(Mesa.objects.count(), 3)
        self.assertEqual(Cliente.objects.count(), 3)
        self.assertEqual(Garcom.objects.count(), 2)
        self.assertEqual(Reserva.objects.count(), 3)
