# Security review

| Риск | Защита в проекте | Где проверить |
| --- | --- | --- |
| SQL injection | Запросы строятся SQLAlchemy select/update и ORM-параметрами; SQL с пользовательскими строками не собирается конкатенацией | `backend/app/repositories` |
| XSS | Текст задач и меток создаётся через DOM `textContent`; строгий CSP разрешает скрипты и стили только с того же origin | `backend/app/static/assets/app.js`, `backend/app/main.py` |
| Утечка паролей | Хранится только Argon2-хеш из pwdlib, login возвращает одинаковую ошибку, неизвестный email также проверяется на dummy hash | `backend/app/core/security.py`, `backend/app/api/routes/auth.py` |
| Подделка или повторное использование токена | PyJWT проверяет подпись, фиксированный алгоритм, `sub` и `exp`; пользователь перечитывается из БД при каждом запросе | `backend/app/core/security.py`, `backend/app/api/deps.py` |
| Доступ к чужой задаче | Каждое чтение и изменение задачи фильтруется одновременно по `task_id` и `owner_id` | `backend/app/repositories/tasks.py` |
| Повышение роли | Регистрация назначает роль `user`; административный список защищён `require_admin`; повышение выполняется операторской CLI-командой | `backend/app/api/routes/admin.py`, `backend/app/scripts/promote_admin.py` |
| CSRF | Access token передаётся в Authorization header и не хранится в cookie; сервер не использует cookie-сессию | `backend/app/static/assets/app.js`, CORS в `backend/app/main.py` |
| Небезопасный CORS | Origins задаются переменной окружения, разрешены только необходимые методы и заголовки, credentials отключены | `.env.example`, `backend/app/main.py` |
| Открытые секреты | Секреты читаются из окружения, `.env` исключён из Git; пример содержит только заменяемые значения | `.gitignore`, `.env.example` |
| Открытая БД и лишние привилегии контейнера | PostgreSQL не публикует порт; API слушает loopback на хосте, работает без root, с read-only filesystem и без Linux capabilities | `docker-compose.yml`, `backend/Dockerfile` |
| HTTPS и перебор запросов | Nginx шаблон включает TLS, HSTS и ограничение частоты API; токены короткоживущие | `nginx/planner.conf` |

До production-запуска нужны дополнительные меры: интеграционные проверки, ограничение частоты авторизации, ротация JWT-ключей, аудит зависимостей, секреты Docker/KMS, мониторинг и регулярное восстановление резервной копии. Таблица описывает реализованные меры и оставшиеся задачи, а не сертификат безопасности.
