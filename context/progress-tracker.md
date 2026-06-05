# Трекер прогресса разработки

## Текущая фаза
Полировка проекта до production-ready уровня (финальный шлифовка для трудоустройства).

## Выполнено (базовый функционал)
- [x] Созданы и вычищены 5 файлов контекста для ИИ-агента.
- [x] **Шаг 0**: Создание файла `.env.example` и базовая настройка `settings.py`.
- [x] **Шаг 1**: Создание кастомных моделей `CustomUser`, `Role`, `BusinessElement`, `AccessRules`. Миграции.
- [x] **Шаг 2**: Seed-команда для заполнения БД тестовыми данными.
- [x] **Шаг 3**: Регистрация, Логин (JWT через PyJWT + bcrypt).
- [x] **Шаг 4**: `CustomJWTAuthentication` (проверка is_active) и `RBACPermission`.
- [x] **Шаг 5**: Профиль (обновление) и мягкое удаление пользователя.
- [x] **Шаг 6**: Mock-Views (`/api/orders/`, `/api/products/`) с RBAC.
- [x] **Шаг 7**: API управления правилами доступа (только admin).
- [x] **Шаг 8**: README со схемой БД (Mermaid) и curl-примерами.

## Доработки для production-ready (текущая итерация)
- [x] **Шаг 9**: BUGFIX — path parameter `id` -> `pk` в OrderListView и urls.py.
- [x] **Шаг 10**: TokenBlacklist модель + миграция + LogoutView.
- [x] **Шаг 11**: Docker: Dockerfile + docker-compose.yml + entrypoint.
- [x] **Шаг 12**: pytest-тесты (conftest, factories, auth, rbac, profile, security) — 42/42 pass.
- [x] **Шаг 13**: Swagger/OpenAPI (drf-spectacular) — `/api/docs/`.
- [x] **Шаг 14**: CORS (django-cors-headers).
- [x] **Шаг 15**: CI (GitHub Actions: ruff + pytest).
- [x] **Шаг 16**: pre-commit (ruff).
- [x] **Шаг 17**: Финальный README (все новые endpoint'ы, Docker, тесты).
- [x] **Шаг 18**: Финальная проверка: ruff clean, pytest 42/42, runserver smoke-test (200/401/403).

## Открытые вопросы (Open Questions)
- Нет. План утверждён.
