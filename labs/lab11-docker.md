# Лабораторная 11 — контейнеризация приложения

## Цель

Собрать API и PostgreSQL с повторяемой конфигурацией, хранением данных, проверкой готовности и минимальными правами процесса.

## Контейнеры

`backend/Dockerfile` использует два этапа: сборку Python-окружения и отдельный runtime-образ. API работает без root и запускает Alembic-миграции перед Uvicorn. `docker-compose.yml` описывает API и PostgreSQL, приватную сеть, именованный том базы, зависимость от healthcheck PostgreSQL, healthcheck API и рестарт после ошибки.

API публикуется только на `127.0.0.1:8000`, чтобы внешний трафик принимал Nginx. У Postgres нет публичного порта. Контейнер API использует read-only файловую систему, временный `/tmp`, удалённые capabilities и `no-new-privileges`.

## Запуск и проверка

```powershell
Copy-Item .env.example .env
# Замените демонстрационные секреты в .env
docker compose up --build -d
docker compose ps
docker compose logs --tail=100 api
```

Перед запуском замените секреты. `docker compose ps` показывает состояние контейнеров; API должен отвечать `ready` на `/health/ready`. Данные сохраняются в томе `postgres_data` при пересоздании контейнера.
