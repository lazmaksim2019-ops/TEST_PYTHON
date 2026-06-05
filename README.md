# Кастомная система аутентификации и авторизации (RBAC) на Django/DRF

Кастомная система аутентификации и авторизации на основе ролей (RBAC), реализованная вручную без использования стандартных механизмов Django Auth или сторонних пакетов (simplejwt).

## Особенности реализации

- **Ручная генерация JWT** через PyJWT (без simplejwt) с `jti` (уникальный ID токена)
- **Кастомная аутентификация** через `CustomJWTAuthentication` с проверкой `is_active` и blacklist
- **Кастомная авторизация** через `RBACPermission` с матрицей прав доступа (роль × бизнес-элемент)
- **Logout с blacklist токенов** — токен добавляется в `TokenBlacklist`, повторное использование блокируется
- **Мягкое удаление пользователей** (`is_active=False`)
- **API для управления правилами доступа** (только для admin)
- **Mock-Views** для демонстрации работы системы прав (200/401/403)
- **Docker** — `docker compose up` для локального запуска с PostgreSQL
- **Тесты** — 42 pytest-теста (регистрация, логин, logout, профиль, RBAC, object permissions, blacklist)
- **Swagger/OpenAPI** — автоматическая документация по `/api/docs/`
- **CI** — GitHub Actions (ruff lint + pytest)
- **CORS** — настроен `django-cors-headers`

## Технологический стек

| Компонент | Технология |
|-----------|------------|
| Framework | Django 5.x + Django REST Framework 3.17 |
| Database | PostgreSQL (или SQLite для разработки) |
| JWT | PyJWT (ручная работа с токенами) |
| Хеширование | bcrypt |
| Тестирование | pytest + pytest-django + factory_boy |
| Документация | drf-spectacular (Swagger) |
| Инфраструктура | Docker + Docker Compose |
| CI | GitHub Actions (ruff + pytest) |
| CORS | django-cors-headers |

## Схема базы данных

```mermaid
erDiagram
    CustomUser ||--o{ Role : has
    CustomUser {
        int id PK
        string email UK
        string password
        string full_name
        boolean is_active
        int role_id FK
    }
    Role ||--o{ AccessRules : defines
    Role {
        int id PK
        string name
    }
    BusinessElement ||--o{ AccessRules : controls
    BusinessElement {
        int id PK
        string name
    }
    AccessRules {
        int id PK
        int role_id FK
        int element_id FK
        boolean can_create
        boolean can_read
        boolean can_read_all
        boolean can_update
        boolean can_delete
    }
```

## Структура проекта

```
project/
├── apps/
│   ├── users/          # Модель CustomUser, регистрация, логин, профиль
│   ├── rbac/           # Модели Role, BusinessElement, AccessRules + API админа
│   ├── security/       # CustomJWTAuthentication, RBACPermission, сервисы JWT
│   └── business_mock/  # Mock-Views для демонстрации RBAC (orders, products)
├── config/             # Настройки Django (settings, urls, wsgi)
├── context/            # Документация для ИИ-агента (AGENTS.md, архитектура)
├── .env.example        # Шаблон переменных окружения
├── manage.py
└── requirements.txt
```

### Назначение приложений

- **apps/users** — кастомная модель `CustomUser` (AbstractBaseUser), регистрация, логин, профиль, мягкое удаление
- **apps/rbac** — модели `Role`, `BusinessElement`, `AccessRules` + `AccessRulesViewSet` для управления правилами (только admin)
- **apps/security** — `CustomJWTAuthentication` (проверка JWT + `is_active`), `RBACPermission` (проверка матрицы прав), `IsAdminRole`, сервисы генерации/декодирования JWT
- **apps/business_mock** — `OrderListView` и `ProductListView` для демонстрации работы RBAC

## Инструкция по запуску

### Вариант 1: Docker (рекомендуется)

```bash
# 1. Клонирование репозитория
git clone https://github.com/lazmaksim2019-ops/TEST_PYTHON.git
cd TEST_PYTHON

# 2. Настройка .env (скопировать из шаблона)
cp .env.example .env

# 3. Запуск через Docker Compose
docker compose up --build
```

### Вариант 2: Локальный запуск

```bash
# 1. Создание виртуального окружения
python -m venv venv
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows

# 2. Установка зависимостей
pip install -r requirements.txt

# 3. Настройка .env (скопировать из шаблона)
cp .env.example .env

# 4. Применение миграций
python manage.py migrate

# 5. Заполнение тестовыми данными
python manage.py seed_data

# 6. Запуск сервера
python manage.py runserver
```

### Запуск тестов

```bash
pytest -v --no-header --tb=short
```

### Проверка стиля кода (ruff)

```bash
ruff check .
```

## Тестовые учетные записи

После выполнения `python manage.py seed_data`:

| Email | Пароль | Роль |
|-------|--------|------|
| admin@test.com | admin123 | admin |
| manager@test.com | manager123 | manager |
| user@test.com | user123 | user |

## Демонстрация работы API

### Аутентификация

```bash
# Регистрация нового пользователя
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"email":"new@user.com","password":"Pass1234!","password_confirm":"Pass1234!","full_name":"New User"}'

# Логин (получение JWT-токена)
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@test.com","password":"admin123"}'

# Получение профиля
curl -X GET http://localhost:8000/api/me/ \
  -H "Authorization: Bearer <token>"

# Обновление профиля (PATCH)
curl -X PATCH http://localhost:8000/api/me/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"full_name":"Updated Name"}'

# Мягкое удаление аккаунта
curl -X POST http://localhost:8000/api/me/delete/ \
  -H "Authorization: Bearer <token>"
```

### Демонстрация RBAC (200 / 401 / 403)

```bash
# Сохраняем токены разных ролей
ADMIN=$(curl -s -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@test.com","password":"admin123"}' \
  | python -c "import sys,json; print(json.load(sys.stdin)['token'])")

MANAGER=$(curl -s -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email":"manager@test.com","password":"manager123"}' \
  | python -c "import sys,json; print(json.load(sys.stdin)['token'])")

USER=$(curl -s -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email":"user@test.com","password":"user123"}' \
  | python -c "import sys,json; print(json.load(sys.stdin)['token'])")

# 200 OK — admin (полный доступ)
curl http://localhost:8000/api/orders/ -H "Authorization: Bearer $ADMIN"

# 200 OK — manager (только чтение)
curl http://localhost:8000/api/orders/ -H "Authorization: Bearer $MANAGER"

# 401 Unauthorized — без токена
curl http://localhost:8000/api/orders/

# 403 Forbidden — manager пытается создать заказ (нет can_create)
curl -X POST http://localhost:8000/api/orders/ \
  -H "Authorization: Bearer $MANAGER" \
  -H "Content-Type: application/json" \
  -d '{}'

# 403 Forbidden — guest пытается читать товары (нет прав)
curl http://localhost:8000/api/products/
```

### Управление правилами доступа (только admin)

```bash
# 200 OK — admin получает список правил
curl http://localhost:8000/api/admin/rules/ -H "Authorization: Bearer $ADMIN"

# 201 Created — admin создаёт новое правило
curl -X POST http://localhost:8000/api/admin/rules/ \
  -H "Authorization: Bearer $ADMIN" \
  -H "Content-Type: application/json" \
  -d '{"role":4,"element":1,"can_read":true,"can_create":false,"can_update":false,"can_delete":false,"can_read_all":false}'

# 403 Forbidden — manager пытается получить правила
curl http://localhost:8000/api/admin/rules/ -H "Authorization: Bearer $MANAGER"

# 401 Unauthorized — без токена
curl http://localhost:8000/api/admin/rules/
```

## Архитектурные решения

### Почему Django/DRF вместо FastAPI

Проект реализует классическую корпоративную бизнес-логику с ORM, миграциями и админ-панелью. Django ORM предоставляет богатый набор инструментов для работы с реляционными БД (сложные запросы, транзакции, миграции), а DRF — зрелый фреймворк для построения REST API с сериализацией, валидацией и системой разрешений.

### Почему кастомная JWT-логика вместо simplejwt

Требованием ТЗ была реализация собственной логики аутентификации для полного контроля над процессом. PyJWT используется только как криптографическая библиотека для подписи и верификации токенов, вся логика жизненного цикла токена (генерация, декодирование, проверка) реализована вручную.

### Проверка is_active в CustomJWTAuthentication

При каждом запросе с JWT-токеном система:
1. Декодирует токен и извлекает `user_id`
2. Находит пользователя в БД
3. **Проверяет `user.is_active == True`**
4. Если `False` — возвращает 401 Unauthorized

Это обеспечивает защиту от повторного использования токена после мягкого удаления аккаунта.

### Матрица прав доступа в RBACPermission

Авторизация работает по принципу трёх измерений: **Роль × Бизнес-элемент × Действие**.

- `has_permission` — проверяет, может ли роль выполнить действие (read/create/update/delete) над бизнес-элементом
- `has_object_permission` — проверяет, может ли пользователь работать с конкретным объектом (владелец или `can_read_all`)

Действия маппятся из HTTP-методов: GET→read, POST→create, PUT/PATCH→update, DELETE→delete.

## Безопасность

- Пароли хешируются через **bcrypt** (встроенный хешер Django)
- JWT-токены подписываются через **HS256**
- **Проверка `is_active`** при каждом запросе — защита от повторного использования токена после мягкого удаления
- Все секреты хранятся в **переменных окружения** (`.env`)
- Кастомная аутентификация и авторизация — **без использования django.contrib.auth** (полный контроль)

## API Endpoints

| Метод | URL | Описание | Доступ |
|-------|-----|----------|--------|
| POST | `/api/auth/register/` | Регистрация | AllowAny |
| POST | `/api/auth/login/` | Логин | AllowAny |
| POST | `/api/auth/logout/` | Выход (blacklist токена) | Authenticated |
| GET | `/api/me/` | Профиль | Authenticated |
| PUT/PATCH | `/api/me/` | Обновление профиля | Authenticated |
| POST | `/api/me/delete/` | Мягкое удаление | Authenticated |
| GET | `/api/orders/` | Список заказов (mock) | RBAC |
| POST | `/api/orders/` | Создание заказа (mock) | RBAC |
| DELETE | `/api/orders/<pk>/` | Удаление заказа (mock) | RBAC + Object |
| GET | `/api/products/` | Список товаров (mock) | RBAC |
| GET | `/api/admin/rules/` | Список правил | Admin |
| POST | `/api/admin/rules/` | Создание правила | Admin |
| GET | `/api/admin/rules/<id>/` | Детали правила | Admin |
| PUT/PATCH | `/api/admin/rules/<id>/` | Обновление правила | Admin |
| DELETE | `/api/admin/rules/<id>/` | Удаление правила | Admin |
| GET | `/api/schema/` | OpenAPI schema (JSON) | AllowAny |
| GET | `/api/docs/` | Swagger UI документация | AllowAny |

## Контакты

Проект разработан в рамках тестового задания. По вопросам обращайтесь к автору.
