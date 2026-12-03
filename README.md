# Projeto Final Back-End (Parte 1) — Grupo 23: Restaurante (Reserva de Mesas)

## Integrantes do Grupo 23

- **Carlos Alexandre Oliveira dos Santos**
- **Mateus Frota Mesquita**
- **Gabriel Sousa Carvalho**
- **Pedro Rafael Rocha Fernandes**
- **Arthur Almeida Pereira**

---

## Descrição do Problema

Restaurantes com alto fluxo de clientes enfrentam problemas frequentes de superlotação, conflitos de horários na mesma mesa e falta de controle sobre desistências ou chegadas. Esta API REST, construída com **Django** e **Django REST Framework (DRF)**, centraliza o gerenciamento de reservas de mesas por data e horário, impedindo reservas duplicadas para a mesma mesa no mesmo horário, validando a capacidade permitida (1 a 12 pessoas) e controlando o ciclo de vida de cada reserva (`confirmada`, `concluida` e `cancelada`).

---

## Tecnologias Utilizadas

- **Python 3.12+**
- **Django 6.1**
- **Django REST Framework 3.18**
- **SQLite** (desenvolvimento local)

---

## Como Instalar e Rodar o Projeto

### 1. Clonar o repositório

```bash
git clone https://github.com/mat-frota/projeto-backend-grupo23-reservas.git
cd projeto-backend-grupo23-reservas
```

### 2. Criar e ativar o ambiente virtual (`venv`)

**No Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**No Linux / macOS:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Instalar as dependências

```bash
pip install -r requirements.txt
```

### 4. Aplicar as migrações do banco de dados

```bash
python manage.py migrate
```

### 5. Criar um superusuário (acesso ao Django Admin)

```bash
python manage.py createsuperuser
```

### 6. Executar os testes automatizados (opcional / ponto extra)

```bash
python manage.py test
```

### 7. Iniciar o servidor de desenvolvimento

```bash
python manage.py runserver
```

- **API Base:** `http://127.0.0.1:8000/api/reservas/`
- **Resumo (APIView):** `http://127.0.0.1:8000/api/reservas/resumo/`
- **Painel Admin:** `http://127.0.0.1:8000/admin/`

---

## Tabela de Endpoints

| Verbo | Rota | Descrição | Status de Sucesso | Possíveis Erros |
| :--- | :--- | :--- | :---: | :---: |
| `GET` | `/api/reservas/` | Lista todas as reservas (com paginação, filtros, busca e ordenação) | `200 OK` | `400 Bad Request` |
| `POST` | `/api/reservas/` | Cria uma nova reserva de mesa | `201 Created` | `400 Bad Request` |
| `GET` | `/api/reservas/<id>/` | Detalha uma reserva específica pelo ID | `200 OK` | `404 Not Found` |
| `PUT` | `/api/reservas/<id>/` | Substitui todos os dados de uma reserva existente | `200 OK` | `400`, `404` |
| `PATCH` | `/api/reservas/<id>/` | Atualiza parcialmente os campos de uma reserva | `200 OK` | `400`, `404` |
| `DELETE` | `/api/reservas/<id>/` | Remove uma reserva do sistema | `204 No Content` | `404 Not Found` |
| `POST` | `/api/reservas/<id>/confirmar_chegada/` | **Ação extra (`@action`)**: marca a reserva como `concluida` | `200 OK` | `400`, `404`, `405` |
| `GET` | `/api/reservas/resumo/` | **Rota auxiliar (`APIView`)**: retorna estatísticas gerais das reservas | `200 OK` | `405 Method Not Allowed` |

### Parâmetros de Query String na Listagem (`GET /api/reservas/`)

- **Filtro por data:** `/api/reservas/?data=2026-12-15`
- **Filtro por status:** `/api/reservas/?status=confirmada` (`confirmada`, `concluida` ou `cancelada`)
- **Busca textual (extra):** `/api/reservas/?search=Carlos` (busca em `cliente_nome`, `telefone` e `observacoes`)
- **Ordenação (extra):** `/api/reservas/?ordering=data_hora` ou `/api/reservas/?ordering=-numero_pessoas`
- **Paginação (extra):** `/api/reservas/?page=1` (10 registros por página)

---

## Exemplos de Requisição e Resposta (JSON)

### 1. Criar Reserva — `POST /api/reservas/`

**Requisição:**
```json
{
  "cliente_nome": "Carlos Alexandre",
  "telefone": "(85) 99999-1111",
  "numero_pessoas": 4,
  "data_hora": "2026-12-15T20:00:00-03:00",
  "mesa": 5,
  "observacoes": "Mesa próxima à janela"
}
```

**Resposta (`201 Created`):**
```json
{
  "id": 1,
  "cliente_nome": "Carlos Alexandre",
  "telefone": "(85) 99999-1111",
  "numero_pessoas": 4,
  "data_hora": "2026-12-15T20:00:00-03:00",
  "mesa": 5,
  "status": "confirmada",
  "observacoes": "Mesa próxima à janela",
  "criado_em": "2026-11-27T14:40:00.123456-03:00",
  "atualizado_em": "2026-11-27T14:40:00.123456-03:00"
}
```

---

### 2. Listar Reservas — `GET /api/reservas/`

**Requisição:**
```http
GET /api/reservas/?data=2026-12-15&status=confirmada HTTP/1.1
Host: 127.0.0.1:8000
```

**Resposta (`200 OK`):**
```json
{
  "count": 1,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "cliente_nome": "Carlos Alexandre",
      "telefone": "(85) 99999-1111",
      "numero_pessoas": 4,
      "data_hora": "2026-12-15T20:00:00-03:00",
      "mesa": 5,
      "status": "confirmada",
      "observacoes": "Mesa próxima à janela",
      "criado_em": "2026-11-27T14:40:00.123456-03:00",
      "atualizado_em": "2026-11-27T14:40:00.123456-03:00"
    }
  ]
}
```

---

### 3. Detalhar Reserva — `GET /api/reservas/1/`

**Resposta (`200 OK`):**
```json
{
  "id": 1,
  "cliente_nome": "Carlos Alexandre",
  "telefone": "(85) 99999-1111",
  "numero_pessoas": 4,
  "data_hora": "2026-12-15T20:00:00-03:00",
  "mesa": 5,
  "status": "confirmada",
  "observacoes": "Mesa próxima à janela",
  "criado_em": "2026-11-27T14:40:00.123456-03:00",
  "atualizado_em": "2026-11-27T14:40:00.123456-03:00"
}
```

---

### 4. Substituir Reserva — `PUT /api/reservas/1/`

**Requisição:**
```json
{
  "cliente_nome": "Carlos Alexandre Oliveira",
  "telefone": "(85) 98888-1111",
  "numero_pessoas": 6,
  "data_hora": "2026-12-15T20:00:00-03:00",
  "mesa": 5,
  "status": "confirmada",
  "observacoes": "Reserva atualizada para 6 pessoas"
}
```

**Resposta (`200 OK`):**
```json
{
  "id": 1,
  "cliente_nome": "Carlos Alexandre Oliveira",
  "telefone": "(85) 98888-1111",
  "numero_pessoas": 6,
  "data_hora": "2026-12-15T20:00:00-03:00",
  "mesa": 5,
  "status": "confirmada",
  "observacoes": "Reserva atualizada para 6 pessoas",
  "criado_em": "2026-11-27T14:40:00.123456-03:00",
  "atualizado_em": "2026-11-27T14:42:10.654321-03:00"
}
```

---

### 5. Alterar Parcialmente — `PATCH /api/reservas/1/`

**Requisição:**
```json
{
  "numero_pessoas": 5,
  "observacoes": "Cliente pediu cadeira infantil"
}
```

**Resposta (`200 OK`):**
```json
{
  "id": 1,
  "cliente_nome": "Carlos Alexandre Oliveira",
  "telefone": "(85) 98888-1111",
  "numero_pessoas": 5,
  "data_hora": "2026-12-15T20:00:00-03:00",
  "mesa": 5,
  "status": "confirmada",
  "observacoes": "Cliente pediu cadeira infantil",
  "criado_em": "2026-11-27T14:40:00.123456-03:00",
  "atualizado_em": "2026-11-27T14:43:05.987654-03:00"
}
```

---

### 6. Confirmar Chegada (`@action`) — `POST /api/reservas/1/confirmar_chegada/`

**Resposta de Sucesso (`200 OK`):**
```json
{
  "id": 1,
  "cliente_nome": "Carlos Alexandre Oliveira",
  "telefone": "(85) 98888-1111",
  "numero_pessoas": 5,
  "data_hora": "2026-12-15T20:00:00-03:00",
  "mesa": 5,
  "status": "concluida",
  "observacoes": "Cliente pediu cadeira infantil",
  "criado_em": "2026-11-27T14:40:00.123456-03:00",
  "atualizado_em": "2026-11-27T14:45:00.000000-03:00"
}
```

**Resposta quando a reserva está cancelada (`400 Bad Request`):**
```json
{
  "erro": "Não é possível confirmar a chegada de uma reserva cancelada."
}
```

---

### 7. Resumo das Reservas (`APIView`) — `GET /api/reservas/resumo/`

**Resposta (`200 OK`):**
```json
{
  "total_reservas": 3,
  "por_status": {
    "confirmada": 1,
    "concluida": 1,
    "cancelada": 1
  },
  "total_pessoas_confirmadas": 4
}
```

---

### 8. Remover Reserva — `DELETE /api/reservas/1/`

**Resposta (`204 No Content`):**
*(Sem corpo na resposta)*

---

## Regras de Negócio e Validações Implementadas

1. **Limite de pessoas por reserva:** `numero_pessoas` deve estar obrigatoriamente entre **1 e 12** (`400 Bad Request` caso contrário).
2. **Conflito de mesa e horário:** não é permitido cadastrar ou mover duas reservas ativas para a mesma `mesa` e `data_hora` (`400 Bad Request`). Reservas com status `cancelada` liberam o horário da mesa.
3. **Validação de mesa e nome:** `mesa` deve ser maior ou igual a 1 e `cliente_nome` deve conter ao menos 2 caracteres úteis.
4. **Confirmação de chegada (`confirmar_chegada`):** altera o status de `confirmada` para `concluida`. Se a reserva estiver `cancelada` (ou já `concluida`), retorna `400 Bad Request` com mensagem explicativa em português.

---

## Coleções de Testes e Documentação Complementar

O repositório inclui dois arquivos de coleção exportados na raiz do projeto, cobrindo todos os verbos HTTP, filtros, busca, ordenação, ação extra, rota auxiliar e cenários de erro (`400` e `404`):

- [`postman_collection_reservas.json`](postman_collection_reservas.json) — compatível com **Postman** e **Insomnia** (`Import -> File`).
- [`thunder-collection_reservas.json`](thunder-collection_reservas.json) — compatível com **Thunder Client** no VS Code (`Collections -> ≡ -> Import`).
- [`docs/regras_de_negocio.md`](docs/regras_de_negocio.md) — detalhamento das validações e regras de negócio.
- [`docs/guia_de_testes.md`](docs/guia_de_testes.md) — instruções para rodar os 13 testes automatizados e testar manualmente.
