# Guia Prático de Testes da API — Grupo 23

Este guia reúne as três formas de validar todos os endpoints, verbos HTTP e regras de negócio da API.

---

## 1. Testes Automatizados (`manage.py test`)

O arquivo `reservas/tests.py` contém **13 testes automatizados** usando `APITestCase` do Django REST Framework:

```bash
python manage.py test -v 2
```

Cenários cobertos automaticamente:
- Listagem paginada (`GET /api/reservas/` -> `200 OK`)
- Criação de reserva (`POST /api/reservas/` -> `201 Created`)
- Detalhamento por ID existente (`200 OK`) e ID inexistente (`404 Not Found`)
- Substituição completa (`PUT` -> `200 OK`) e alteração parcial (`PATCH` -> `200 OK`)
- Exclusão (`DELETE` -> `204 No Content`)
- Verbo HTTP não permitido (`405 Method Not Allowed`)
- Limite de `numero_pessoas` entre 1 e 12 (`400 Bad Request`)
- Conflito de mesma `mesa` e `data_hora` (`400 Bad Request`) e liberação quando `cancelada`
- Filtros por query string (`?data=AAAA-MM-DD` e `?status=`)
- Busca textual (`?search=`) e ordenação (`?ordering=`)
- Ação extra `POST /api/reservas/<id>/confirmar_chegada/` (`200 OK` e `400 Bad Request` para cancelada)
- Rota auxiliar `GET /api/reservas/resumo/` escrita com `APIView` (`200 OK`)

---

## 2. Testando via Coleção (Thunder Client / Postman / Insomnia)

Com o servidor rodando (`python manage.py runserver`):

- **No VS Code (Thunder Client):**
  1. Abra a aba **Collections**.
  2. Clique no ícone de menu (`≡`) -> **Import**.
  3. Selecione `thunder-collection_reservas.json` na raiz do projeto.

- **No Postman ou Insomnia:**
  1. Clique em **Import**.
  2. Selecione `postman_collection_reservas.json` na raiz do projeto.

---

## 3. Testando pelo Navegador (Browsable API e Django Admin)

- **Browsable API (DRF):** acesse `http://127.0.0.1:8000/api/reservas/` e `http://127.0.0.1:8000/api/reservas/resumo/` diretamente no navegador.
- **Django Admin:** crie um superusuário com `python manage.py createsuperuser` e acesse `http://127.0.0.1:8000/admin/` para testar `list_display`, `list_filter` e `search_fields`.
