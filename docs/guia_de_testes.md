# Guia de Testes e Verificação em Clone Limpo — Entrega 2 (Grupo 23)

## 1. Subindo o Ambiente MySQL via Docker

```bash
cp .env.example .env
docker compose up -d
docker compose ps
```
Aguarde o status do container `mysql-desafio` aparecer como **`healthy`**.

## 2. Aplicando Migrations e Fixture Inicial

```bash
python manage.py migrate
python manage.py makemigrations --check
python manage.py loaddata dados_iniciais
```

## 3. Executando os Testes Automatizados

```bash
python manage.py test -v 2
```
*(O script `docker/init/01_grant_test_db.sql` já concede permissão ao `desafio_user` sobre `test_%` para criar e destruir o banco temporário de testes sem usar o usuário `root`).*

## 4. Testando os Cenários Principais no Thunder Client / Postman

Importe `docs/thunder-collection_reservas_entrega2.json` (Thunder Client) ou `docs/postman_collection_reservas_entrega2.json` (Postman / Insomnia) e valide:
1. Criação e listagem de `Mesas`, `Clientes` e `Garçons` (`201` / `200`).
2. Criação de `Reserva` enviando `mesa`, `cliente` e `garcom` (`201`).
3. Envio de chave estrangeira inexistente (`"mesa": 9999`) -> retorna `400 Bad Request` com mensagem clara.
4. Filtro pelo relacionamento: `GET /api/reservas/?mesa=2`, `?cliente=1`, `?garcom=1`.
5. Tentativa de apagar mesa ou cliente em uso: `DELETE /api/mesas/2/` -> retorna **`409 Conflict`**.
6. Resumo agregado com `annotate`, `Count` e `Sum`: `GET /api/reservas/resumo/`.
