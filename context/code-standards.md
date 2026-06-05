# Стандарты кодирования

## Общие правила Django/DRF
- Использовать Class-Based Views (`APIView` или `ViewSet`) для чистоты архитектуры.
- Все входные и выходные данные валидируются строго через DRF `Serializers`.
- Бизнес-логику (генерация JWT, проверка матриц доступа) выносить в отдельные сервисные функции (например, `services.py`), не раздувая код вьюшек и моделей.
- Следовать PEP 8, использовать Type Hints (`typing`) для сигнатур методов.
- URL path parameters называть `pk`, а не `id` (Django convention).

## Тестирование (pytest)
- Все тесты в `apps/**/tests/` (рядом с приложением, Django convention).
- Использовать `pytest-django` с `--reuse-db` для ускорения.
- Использовать `factory_boy` для фабрик моделей (вместо fixture-объектов).
- Каждый тест изолирован — не зависит от порядка выполнения и состояния БД.
- Обязательные тесты:
  - Регистрация (200, 400 — email дубликат, пароли не совпадают)
  - Логин (200, 401 — неверные данные)
  - Logout (200, 401 — повторный logout)
  - Профиль (GET, PATCH, DELETE/мягкое удаление)
  - Доступ по ролям (admin/manager/user/guest — 200 vs 403)
  - Аутентификация (401 — без токена, невалидный токен, is_active=False, заблокированный токен)
  - Object-level permissions (owner может удалить свой заказ)
  - Admin API (admin создаёт/читает правила, non-admin — 403)

## Безопасность
- Никогда не логировать (`print`, `logger`) пароли, токены или персональные данные.
- Все конфигурационные секреты (ключи БД, секреты JWT) должны браться из `os.environ` или `django.conf.settings`, а не хардкодиться.
- Не использовать встроенные `django.contrib.auth.models.Permission`. Переопределить `DEFAULT_AUTHENTICATION_CLASSES` и `DEFAULT_PERMISSION_CLASSES` в `settings.py` на наши кастомные классы.
- При ошибках аутентификации выбрасывать `rest_framework.exceptions.AuthenticationFailed` (DRF сам приведет к 401).
- При ошибках авторизации выбрасывать `rest_framework.exceptions.PermissionDenied` (DRF сам приведет к 403).

## Docker
- `Dockerfile` использует официальный `python:3.12-slim`.
- `docker-compose.yml` поднимает 2 сервиса: `web` (Django) и `db` (PostgreSQL 16).
- `.env` файл для переменных окружения (не коммитить).
- `entrypoint.sh` ждёт PostgreSQL, применяет миграции, запускает seed, стартует сервер.

## CI/CD (GitHub Actions)
- Файл `.github/workflows/ci.yml`.
- Триггеры: push/pull_request в main.
- Шаги: checkout, setup Python, install deps, ruff lint, pytest.
- Использовать `postgres` service container для интеграционных тестов (опционально).