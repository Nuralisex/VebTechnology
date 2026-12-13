# Планировщик задач — лабораторные 1–12

Проект развивается от доступной HTML-формы до многопользовательского веб-приложения. Лабораторные 1–6 остаются самостоятельными демонстрациями основных веб-технологий; в лабораторных 7–12 появляется общий FastAPI-бэкенд, PostgreSQL, авторизация и контейнеризация.

## Лабораторные работы

| Работа | Файлы | Содержание |
| --- | --- | --- |
| 1 | `lab1.html` | Семантический HTML5, доступная форма, встроенная валидация |
| 2 | `lab2.html` | Mobile-first CSS, Grid, Flexbox, медиазапросы и переменные |
| 3 | `lab3.html` | JavaScript ES6+, события DOM и localStorage |
| 4 | `lab4.html` | Fetch API, обработка ошибок и пустого ответа |
| 5 | `lab5.html` | React-компоненты, состояние, хуки и Context |
| 6 | `lab6.html` | React Router, валидация формы и обратная связь |
| 7 | `labs/lab07-fastapi.md`, `backend/app/api`, `backend/app/schemas` | FastAPI REST API, схемы Pydantic, pagination, фильтры и OpenAPI |
| 8 | `labs/lab08-postgresql.md`, `backend/app/models`, `backend/app/repositories`, `backend/migrations` | Нормализованная схема PostgreSQL, SQLAlchemy 2.0, Alembic и CRUD через репозиторий |
| 9 | `labs/lab09-security.md`, `backend/app/core/security.py`, `backend/app/api/routes/auth.py` | JWT, Argon2, проверка владельца ресурса и роль администратора |
| 10 | `labs/lab10-git.md`, `CONTRIBUTING.md`, `.github/PULL_REQUEST_TEMPLATE.md` | Ветки, Conventional Commits, ревью и разрешение конфликтов |
| 11 | `labs/lab11-docker.md`, `backend/Dockerfile`, `docker-compose.yml` | Многоэтапная сборка, API, PostgreSQL, сеть, тома и healthcheck |
| 12 | `labs/lab12-deployment.md`, `nginx/planner.conf`, `DEPLOYMENT.md` | HTTPS за Nginx и инструкция развёртывания на VPS |

## Локальный запуск полного проекта

Нужен Docker с Docker Compose. В корне репозитория скопируйте пример конфигурации:

```powershell
Copy-Item .env.example .env
```

Откройте `.env` и замените `POSTGRES_PASSWORD` и `JWT_SECRET_KEY` на случайные длинные значения. Не добавляйте настоящий `.env` в Git. Затем запустите сервисы:

```powershell
docker compose up --build -d
docker compose ps
```

Откройте [http://localhost:8000](http://localhost:8000). Документация API в режиме разработки доступна по адресу [http://localhost:8000/docs](http://localhost:8000/docs). Миграция Alembic запускается контейнером API при старте; данные PostgreSQL хранятся в именованном томе.

Создайте аккаунт через веб-интерфейс. Чтобы выдать зарегистрированному аккаунту роль администратора для просмотра `GET /api/v1/admin/users`, выполните:

```powershell
docker compose exec api python -m app.scripts.promote_admin user@example.com
```

Для просмотра SQL-плана запросов подключитесь к PostgreSQL и выполните запросы из `backend/sql/query_plan.sql`; замените `owner_id = 1` на ID тестового пользователя. На маленькой таблице PostgreSQL может выбрать последовательное чтение даже при наличии индекса — для сравнения заполните таблицу демонстрационными данными.

При открытии интерфейса браузер хранит access token только в памяти вкладки. После обновления страницы нужно войти снова. Текст задач и меток выводится через `textContent`, а SQL строится через ORM-параметры.

## Запуск лабораторных 1–6

Открывайте HTML-файлы из корня. Лабораторные 5–6 используют внешние React-модули, а лабораторные 4–6 — интернет/API; для модульных скриптов применяйте локальный HTTP-сервер:

```powershell
python -m http.server 8001
```

## Git и развёртывание

Правила работы с ветками, Conventional Commits, Pull Request и code review описаны в `CONTRIBUTING.md`. Шаги для VPS и Nginx находятся в `DEPLOYMENT.md`. Ветка продолжения: `codex/lab7-12-backend`.
