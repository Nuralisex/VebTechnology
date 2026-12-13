# Лабораторная 7 — REST API на FastAPI

## Цель

Продолжить планировщик серверным REST API с проверяемыми схемами данных, ресурсной маршрутизацией, пагинацией и фильтрами.

## Реализация

Маршруты пользователей и задач находятся в `backend/app/api/routes/`. Запросы и ответы описаны моделями Pydantic в `backend/app/schemas/`. API задач предоставляет создание, чтение, изменение и удаление записей. Список ограничен параметрами `limit` и `offset`; также доступны фильтры `status`, `priority` и `search`. Для отсутствующей задачи возвращается 404, для неавторизованного запроса — 401, для недостаточной роли — 403.

OpenAPI создаётся FastAPI автоматически по маршрутам и схемам. В режиме разработки документация доступна на `/docs`; в production она отключена.

## Пример проверки

Запустите `docker compose up --build -d`, зарегистрируйте аккаунт через страницу планировщика и войдите. Затем в PowerShell запросите задачи с токеном:

```powershell
$token = Invoke-RestMethod -Method Post `
  -Uri http://localhost:8000/api/v1/auth/token `
  -ContentType 'application/x-www-form-urlencoded' `
  -Body @{ username = 'student@example.com'; password = 'your-password' }
$headers = @{ Authorization = "Bearer $($token.access_token)" }
Invoke-RestMethod -Uri 'http://localhost:8000/api/v1/tasks?limit=10&offset=0&status=todo' `
  -Headers $headers
```

Подставьте email и пароль созданного аккаунта. Ответ списка содержит `items`, `total`, `limit` и `offset`.
