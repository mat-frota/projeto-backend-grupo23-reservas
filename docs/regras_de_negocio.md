# Regras de Negócio e Integridade Relacional — Entrega 2 (Grupo 23)

## 1. Integridade Referencial no MySQL (`on_delete` e Status `409 Conflict`)

- **`Reserva.mesa` -> `Mesa` (`on_delete=models.PROTECT`):**
  Mesas que possuem histórico de reservas não podem ser excluídas do banco de dados. Uma tentativa via `DELETE /api/mesas/<id>/` captura `ProtectedError` e retorna **`409 Conflict`** com mensagem clara em português. Para retirar uma mesa de operação sem perder o histórico, basta atualizar `ativa=false`.
- **`Reserva.cliente` -> `Cliente` (`on_delete=models.PROTECT`):**
  Clientes com reservas cadastradas não podem ser removidos (`DELETE /api/clientes/<id>/` retorna **`409 Conflict`**).
- **`Reserva.garcom` -> `Garcom` (`on_delete=models.SET_NULL`, `null=True, blank=True`):**
  Vínculo opcional. Caso um garçom seja removido (`DELETE /api/garcons/<id>/` -> `204 No Content`), as reservas atendidas por ele permanecem salvas com `garcom = null`.

---

## 2. Unicidade e Restrições no Banco (`UniqueConstraint` e `CheckConstraint`)

- `Mesa.numero`: único (`unique=True`) e `capacidade` entre 1 e 20 (`CheckConstraint`).
- `Cliente.telefone`: único (`unique=True`), impedindo cadastros duplicados.
- `Garcom.matricula`: única (`unique=True`).
- `Reserva`:
  - `UniqueConstraint(fields=["mesa", "data_hora"])`: impede duas reservas para a mesma mesa e horário diretamente no MySQL e no `ReservaSerializer`.
  - `CheckConstraint` garantindo `numero_pessoas` entre 1 e 12.
  - Validação relacional no `ReservaSerializer`: impede reservar uma mesa inativa (`ativa=False`) ou exceder `mesa.capacidade`.
