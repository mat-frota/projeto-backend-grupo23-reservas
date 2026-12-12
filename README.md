# Projeto Final Back-End (Entrega 2) — Grupo 23: Restaurante (Reserva de Mesas com MySQL e Docker)

## Integrantes do Grupo 23

- **Mateus Frota Mesquita** *(Líder / Integrador)*
- **Carlos Alexandre Oliveira dos Santos** *(Modelagem)*
- **Gabriel Sousa Carvalho** *(API)*
- **Pedro Rafael Rocha Fernandes** *(Qualidade)*
- **Arthur Almeida Pereira** *(Documentação)*

---

## Descrição do Problema e Evolução da Entrega 2

Na **Entrega 1**, a API controlava as reservas em uma única tabela SQLite. Na **Entrega 2**, o sistema migra para **MySQL 8.0 rodando em Docker** (`utf8mb4`, usuário dedicado não-root e variáveis via `.env`) e passa a modelar de forma relacional os cadastros de **Mesas**, **Clientes** e **Garçons**. Cada **Reserva** passa a conectar essas três entidades por meio de Chaves Estrangeiras (`ForeignKey`), garantindo integridade referencial no banco (`PROTECT` para históricos que não podem ser apagados, com retorno HTTP `409 Conflict`, e `SET_NULL` para vínculo opcional com garçom), além de validar capacidade física da mesa, disponibilidade de horário `(mesa, data_hora)` e status de atendimento.

---

## Tecnologias Utilizadas

- **Python 3.12+**
- **Django 5.2 LTS** & **Django REST Framework (DRF) 3.18**
- **MySQL 8.0** via **Docker & Docker Compose**
- **mysqlclient** & **python-dotenv**
- **DBeaver** (inspeção das tabelas e diagrama relacional)

---

## Diagrama Entidade-Relacionamento (DER)

```mermaid
erDiagram
    MESA ||--o{ RESERVA : "recebe (PROTECT)"
    CLIENTE ||--o{ RESERVA : "realiza (PROTECT)"
    GARCOM |o--o{ RESERVA : "atende (SET_NULL)"

    MESA {
        bigint id PK
        int_unsigned numero UK
        int_unsigned capacidade
        varchar_20 area
        tinyint_1 ativa
    }

    CLIENTE {
        bigint id PK
        varchar_120 nome
        varchar_15 telefone UK
        varchar_254 email
        longtext observacoes
    }

    GARCOM {
        bigint id PK
        varchar_120 nome
        varchar_20 matricula UK
        varchar_15 telefone
        varchar_20 turno
    }

    RESERVA {
        bigint id PK
        bigint mesa_id FK
        bigint cliente_id FK
        bigint garcom_id FK
        int_unsigned numero_pessoas
        datetime data_hora
        varchar_20 status
        longtext observacoes
        datetime criado_em
        datetime atualizado_em
    }
```

---

## Tabela das Entidades, Relacionamentos e `on_delete`

| Entidade | Campos Próprios e Restrições | Relacionamentos (`ForeignKey` / `related_name`) | `on_delete` Escolhido | Motivo da Escolha |
| :--- | :--- | :--- | :---: | :--- |
| **`Mesa`** | `numero` (`PosInt`, `unique=True`), `capacidade` (`PosInt`, `CheckConstraint` 1..20), `area` (`salao`, `varanda`, `reservado`), `ativa` (`Bool`) | Pai de `Reserva` (`related_name="reservas"`) | — | Cadastro físico do salão; mesas desativadas usam `ativa=False`. |
| **`Cliente`** | `nome` (`Char 120`), `telefone` (`Char 15`, `unique=True`), `email` (`Email`, opcional), `observacoes` (`Text`, opcional) | Pai de `Reserva` (`related_name="reservas"`) | — | Evita duplicidade de clientes pelo telefone único. |
| **`Garcom`** | `nome` (`Char 120`), `matricula` (`Char 20`, `unique=True`), `telefone` (`Char 15`), `turno` (`almoco`, `jantar`) | Pai opcional de `Reserva` (`related_name="reservas"`) | — | Identifica o atendente por matrícula única e turno. |
| **`Reserva`** | `numero_pessoas` (`PosInt`, `CheckConstraint` 1..12), `data_hora` (`DateTime`, `db_index=True`), `status` (`confirmada`, `concluida`, `cancelada`), `observacoes`, `criado_em`, `atualizado_em`, `UniqueConstraint(mesa, data_hora)`, `Index(mesa, data_hora)` | `mesa` -> `Mesa` (N:1)<br>`cliente` -> `Cliente` (N:1)<br>`garcom` -> `Garcom` (N:1, `null=True`) | `mesa`: **`PROTECT`**<br>`cliente`: **`PROTECT`**<br>`garcom`: **`SET_NULL`** | **`PROTECT`** em `Mesa` e `Cliente` impede apagar cadastros com histórico de reservas (devolvendo HTTP `409 Conflict`). **`SET_NULL`** em `Garcom` permite reservas sem garçom escalado e preserva o histórico caso um garçom seja desligado. |

---

## Como Instalar e Rodar do Zero

### 1. Clonar o repositório

```bash
git clone https://github.com/mat-frota/projeto-backend-grupo23-reservas.git
cd projeto-backend-grupo23-reservas
```

### 2. Criar o arquivo `.env` a partir do `.env.example`

**No Windows (PowerShell):**
```powershell
Copy-Item .env.example .env
```

**No Linux / macOS:**
```bash
cp .env.example .env
```
*(Abra o arquivo `.env` e defina senhas seguras para `MYSQL_ROOT_PASSWORD`, `MYSQL_PASSWORD` e `DB_PASSWORD` — mantendo `MYSQL_PASSWORD` igual a `DB_PASSWORD`).*

### 3. Subir o banco de dados MySQL 8.0 no Docker

```bash
docker compose up -d
```

Verifique se o container está com status **`healthy`**:
```bash
docker compose ps
```

### 4. Criar e ativar o ambiente virtual (`venv`)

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

### 5. Instalar as dependências

```bash
pip install -r requirements.txt
```

### 6. Aplicar as migrações no MySQL

```bash
python manage.py migrate
python manage.py makemigrations --check
```

### 7. Carregar dados iniciais de exemplo (opcional — Ponto Extra `loaddata`)

```bash
python manage.py loaddata dados_iniciais
```

### 8. Criar um superusuário para o Django Admin

```bash
python manage.py createsuperuser
```

### 9. Executar a suíte de testes automatizados

```bash
python manage.py test
```

### 10. Iniciar o servidor de desenvolvimento

```bash
python manage.py runserver
```

---

## Inspeção no DBeaver (Prints)

Para conectar o **DBeaver** ao container MySQL:
- **Host:** `127.0.0.1` | **Port:** `3306`
- **Database:** `desafio_db` | **Username:** `desafio_user` | **Password:** *(a senha definida no seu `.env`)*
- *(Na aba **Driver Properties**, caso apareça erro de chave pública no MySQL 8, defina `allowPublicKeyRetrieval = true` e `useSSL = false`).*

### Prints do DBeaver
- Tabelas criadas no schema `desafio_db`: `docs/prints/dbeaver_tabelas.png`
- Diagrama relacional gerado no DBeaver (*View Diagram*): `docs/prints/dbeaver_diagrama.png`

*(Coloque as capturas de tela do DBeaver na pasta `docs/prints/` para exibição direta abaixo):*

![Tabelas no DBeaver](docs/prints/dbeaver_tabelas.png)
![Diagrama ER no DBeaver](docs/prints/dbeaver_diagrama.png)

---

## Tabela Completa de Endpoints

| Verbo | Rota | Descrição | Sucesso | Erros |
| :--- | :--- | :--- | :---: | :---: |
| `GET` | `/api/mesas/` | Lista mesas (aceita `?area=`, `?ativa=`, `?search=`, `?ordering=`) | `200` | — |
| `POST` | `/api/mesas/` | Cadastra nova mesa | `201` | `400` |
| `GET/PUT/PATCH` | `/api/mesas/<id>/` | Detalha, substitui ou altera parcialmente uma mesa | `200` | `400`, `404` |
| `DELETE` | `/api/mesas/<id>/` | Remove mesa livre (`409` se houver reservas vinculadas via `PROTECT`) | `204` | `404`, **`409`** |
| `GET` | `/api/clientes/` | Lista clientes (aceita `?search=` e `?ordering=`) | `200` | — |
| `POST` | `/api/clientes/` | Cadastra novo cliente (telefone único) | `201` | `400` |
| `GET/PUT/PATCH` | `/api/clientes/<id>/` | Detalha, substitui ou altera parcialmente um cliente | `200` | `400`, `404` |
| `DELETE` | `/api/clientes/<id>/` | Remove cliente sem histórico (`409` se possuir reservas via `PROTECT`) | `204` | `404`, **`409`** |
| `GET` | `/api/garcons/` | Lista garçons (aceita `?turno=`, `?search=`, `?ordering=`) | `200` | — |
| `POST` | `/api/garcons/` | Cadastra novo garçom (matrícula única) | `201` | `400` |
| `GET/PUT/PATCH` | `/api/garcons/<id>/` | Detalha, substitui ou altera parcialmente um garçom | `200` | `400`, `404` |
| `DELETE` | `/api/garcons/<id>/` | Remove garçom (aplica `SET_NULL` nas reservas associadas) | `204` | `404` |
| `GET` | `/api/reservas/` | Lista reservas (filtros: `?mesa=`, `?cliente=`, `?garcom=`, `?data=`, `?status=`) | `200` | `400` |
| `POST` | `/api/reservas/` | Cria reserva enviando FKs (`mesa`, `cliente`, `garcom`) | `201` | `400` |
| `GET/PUT/PATCH` | `/api/reservas/<id>/` | Detalha, substitui ou altera parcialmente uma reserva | `200` | `400`, `404` |
| `DELETE` | `/api/reservas/<id>/` | Remove uma reserva | `204` | `404` |
| `POST` | `/api/reservas/<id>/confirmar_chegada/` | **`@action`**: muda status para `concluida` (`400` se `cancelada`) | `200` | `400`, `404`, `405` |
| `GET` | `/api/reservas/resumo/` | **`APIView`**: resumo com agregações `annotate`, `Count` e `Sum` por status, área e garçom | `200` | `405` |

---

## Exemplos de Requisição e Resposta (JSON)

### 1. Cadastrar Mesa — `POST /api/mesas/` (`201 Created`)
**Requisição:**
```json
{
  "numero": 5,
  "capacidade": 6,
  "area": "varanda",
  "ativa": true
}
```
**Resposta:**
```json
{
  "id": 1,
  "numero": 5,
  "capacidade": 6,
  "area": "varanda",
  "ativa": true
}
```

### 2. Cadastrar Cliente — `POST /api/clientes/` (`201 Created`)
**Requisição:**
```json
{
  "nome": "Carlos Alexandre Oliveira",
  "telefone": "85999991111",
  "email": "carlos@exemplo.com",
  "observacoes": "Prefere mesa na varanda"
}
```
**Resposta:**
```json
{
  "id": 1,
  "nome": "Carlos Alexandre Oliveira",
  "telefone": "85999991111",
  "email": "carlos@exemplo.com",
  "observacoes": "Prefere mesa na varanda"
}
```

### 3. Cadastrar Garçom — `POST /api/garcons/` (`201 Created`)
**Requisição:**
```json
{
  "nome": "Pedro Rafael Rocha",
  "matricula": "GAR-001",
  "telefone": "85988884444",
  "turno": "jantar"
}
```
**Resposta:**
```json
{
  "id": 1,
  "nome": "Pedro Rafael Rocha",
  "matricula": "GAR-001",
  "telefone": "85988884444",
  "turno": "jantar"
}
```

### 4. Criar Reserva com Chaves Estrangeiras — `POST /api/reservas/` (`201 Created`)
**Requisição:**
```json
{
  "mesa": 1,
  "cliente": 1,
  "garcom": 1,
  "numero_pessoas": 4,
  "data_hora": "2026-12-15T20:00:00-03:00",
  "observacoes": "Jantar em família"
}
```
**Resposta:**
```json
{
  "id": 1,
  "mesa": 1,
  "mesa_numero": 5,
  "cliente": 1,
  "cliente_nome": "Carlos Alexandre Oliveira",
  "garcom": 1,
  "garcom_nome": "Pedro Rafael Rocha",
  "numero_pessoas": 4,
  "data_hora": "2026-12-15T20:00:00-03:00",
  "status": "confirmada",
  "observacoes": "Jantar em família",
  "criado_em": "2026-12-09T14:00:00.000000-03:00",
  "atualizado_em": "2026-12-09T14:00:00.000000-03:00"
}
```

### 5. Erro `409 Conflict` ao Excluir Registro Pai em Uso (`PROTECT`) — `DELETE /api/mesas/1/`
**Resposta (`409 Conflict`):**
```json
{
  "erro": "Não é possível excluir esta mesa pois existem reservas vinculadas a ela."
}
```

### 6. Resumo Agregado (`annotate` + `Count`/`Sum`) — `GET /api/reservas/resumo/` (`200 OK`)
```json
{
  "total_reservas": 3,
  "total_mesas": 3,
  "total_clientes": 3,
  "total_garcons": 2,
  "por_status": {
    "confirmada": 2,
    "concluida": 0,
    "cancelada": 1
  },
  "total_pessoas_confirmadas": 12,
  "por_area": [
    {"area": "reservado", "total_reservas": 1, "total_pessoas": 8},
    {"area": "salao", "total_reservas": 1, "total_pessoas": 2},
    {"area": "varanda", "total_reservas": 1, "total_pessoas": 4}
  ],
  "por_garcom": [
    {"id": 1, "nome": "Pedro Rafael Rocha", "turno": "jantar", "total_reservas": 1},
    {"id": 2, "nome": "Arthur Almeida Pereira", "turno": "almoco", "total_reservas": 1}
  ]
}
```

---

## Backup e Restauração do Banco MySQL (`mysqldump` — Ponto Extra 4.5)

Com o container `mysql-desafio` em execução:

**Gerar backup (`.sql`):**
```bash
docker exec mysql-desafio sh -c 'exec mysqldump --no-tablespaces -u"$MYSQL_USER" -p"$MYSQL_PASSWORD" "$MYSQL_DATABASE"' > backup_restaurante.sql
```

**Restaurar backup em um banco MySQL:**
```bash
docker exec -i mysql-desafio sh -c 'exec mysql -u"$MYSQL_USER" -p"$MYSQL_PASSWORD" "$MYSQL_DATABASE"' < backup_restaurante.sql
```

---

## Coleções de Requisições (Thunder Client & Postman)

As coleções atualizadas da Entrega 2 encontram-se na pasta `docs/`:
- [`docs/thunder-collection_reservas_entrega2.json`](docs/thunder-collection_reservas_entrega2.json)
- [`docs/postman_collection_reservas_entrega2.json`](docs/postman_collection_reservas_entrega2.json)
