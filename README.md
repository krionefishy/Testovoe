# Запуск с Docker

```bash
docker-compose up --build
```

Приложение доступно: http://localhost:8000

## API ключ

Все запросы требуют заголовок: `X-API-Key: key`

## Тестовый запрос

```bash
curl -X 'GET' \
  'http://localhost:8000/api/organizations/1' \
  -H 'accept: application/json' \
  -H 'x-api-key: key'
```

## Документация API

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
