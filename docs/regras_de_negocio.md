# Regras de Negócio e Validações — Grupo 23 (Restaurante)

Este documento detalha as regras de domínio aplicadas pela API de **Reserva de Mesas** no `ReservaSerializer` e na `ReservaViewSet`.

---

## 1. Ciclo de Vida da Reserva (`status`)

Cada reserva possui um campo `status` com três estados possíveis (sem acentuação no banco/JSON):

| Valor | Descrição | Como é definido |
| :--- | :--- | :--- |
| `confirmada` | Reserva ativa aguardando o comparecimento do cliente | Valor padrão (`default`) ao criar uma reserva |
| `concluida` | Cliente compareceu ao restaurante e ocupou a mesa | Via `POST /api/reservas/<id>/confirmar_chegada/` (ou atualização) |
| `cancelada` | Reserva desmarcada; libera a mesa e horário para outros clientes | Via `PATCH` ou `PUT` alterando o campo `status` |

---

## 2. Validações de Entrada (`ReservaSerializer`)

1. **Capacidade permitida (`numero_pessoas`):**
   - Deve estar obrigatoriamente entre **1 e 12 pessoas**.
   - Valores menores que `1` ou maiores que `12` retornam `400 Bad Request` com a mensagem: `"O número de pessoas deve estar entre 1 e 12."`

2. **Identificação da mesa (`mesa`):**
   - Deve ser um número inteiro maior ou igual a `1`.
   - Caso contrário, retorna `400 Bad Request` com a mensagem: `"O número da mesa deve ser maior ou igual a 1."`

3. **Nome do cliente (`cliente_nome`):**
   - Espaços extras nas extremidades são removidos automaticamente e o nome deve ter pelo menos `2` caracteres úteis.

4. **Bloqueio de conflito de horário (`mesa` + `data_hora`):**
   - Não são permitidas duas reservas ativas para a mesma `mesa` no mesmo `data_hora`.
   - Em atualizações (`PUT` / `PATCH`), o próprio registro (`self.instance.pk`) é ignorado na verificação para evitar falso conflito consigo mesmo.
   - Reservas com status `cancelada` não bloqueiam o horário da mesa.

---

## 3. Regra da Ação Extra (`confirmar_chegada`)

- **Rota:** `POST /api/reservas/<id>/confirmar_chegada/`
- **Comportamento:**
  - Se o ID não existir: retorna `404 Not Found`.
  - Se a reserva estiver `cancelada`: bloqueia a operação e retorna `400 Bad Request` (`"Não é possível confirmar a chegada de uma reserva cancelada."`).
  - Se a reserva já estiver `concluida`: retorna `400 Bad Request` informando que a chegada já foi registrada.
  - Se a reserva estiver `confirmada`: altera o status para `concluida`, salva no banco e retorna `200 OK` com os dados atualizados.
