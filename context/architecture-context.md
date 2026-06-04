# Архитектурный контекст (Django / DRF)

## Технологический стек
| Слой | Технология | Роль в проекте |
|---|---|---|
| Framework | Django 5.x + DRF | Основной фреймворк для построения API. |
| Database | PostgreSQL | Хранение пользователей, ролей и правил доступа. |
| Crypto | `bcrypt` + `PyJWT` | Хеширование паролей и ручная генерация/валидация токенов. |

## Структура приложений (System Boundaries)
- `apps/users/`: Модель `CustomUser`, регистрация, профиль, мягкое удаление.
- `apps/security/`: Кастомные классы `CustomJWTAuthentication` и `RBACPermission`.
- `apps/rbac/`: Модели `Role`, `BusinessElement`, `AccessRules` и API для админа.
- `apps/business_mock/`: Mock-представления (например, "Заказы") для проверки прав.

## Схема базы данных (RBAC Schema)
1. `CustomUser`: id, email (unique), password (hash), full_name, is_active (default=True), role (FK to Role).
2. `Role`: id, name (admin, manager, user, guest).
3. `BusinessElement`: id, name (products, orders).
4. `AccessRules`: id, role (FK), element (FK), can_create (bool), can_read (bool), can_read_all (bool), can_update (bool), can_delete (bool).

## Неизменные правила (Invariants)
- Пароли хешируются строго через `bcrypt` перед сохранением в БД.
- **Критично:** При кастомной проверке JWT-токена (`CustomJWTAuthentication`) система ОБЯЗАНА проверять флаг `user.is_active == True`. Если False — возвращать 401, даже если токен валиден.
- Разграничение прав идет через `RBACPermission`. Если у роли нет флага на действие в `AccessRules` для запрошенного `BusinessElement` — DRF отдает 403 Forbidden.
- Мягкое удаление пользователя переводит `is_active` в `False`.