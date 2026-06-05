# Проект: Кастомная система аутентификации и авторизации (Django / DRF)

## Обзор системы
Backend-приложение на Django Rest Framework и PostgreSQL, реализующее ручную (не "из коробки") систему управления доступом на основе ролей (RBAC).

## Цели проекта
1. Управление пользователями: регистрация (ФИО, email, пароль), login, logout (c blacklist), редактирование профиля и мягкое удаление (`is_active=False`).
2. Кастомная RBAC система: динамическое управление доступом к бизнес-элементам через кастомные таблицы правил в БД.
3. Собственная JWT-аутентификация: ручной парсинг хедера `Authorization` через кастомный класс DRF с использованием `PyJWT` и `bcrypt`.
4. Демонстрация: Mock-Views для проверки ответов 200 (OK), 401 (Unauthorized) и 403 (Forbidden).
5. Контейнеризация: Docker + Docker Compose (PostgreSQL).
6. Тестирование: pytest (unit + integration тесты для всех сценариев).
7. Документация: Swagger/OpenAPI (drf-spectacular).

## Критерии приемки (Acceptance Criteria)
- Код не использует стандартные `django.contrib.auth` permissions без кастомной обертки.
- Предоставлен файл `.env.example`.
- Предоставлены `curl`-команды для проверки сценариев: 200 (OK), 401 (Unauthorized), 403 (Forbidden).
- В README.md присутствует схема базы данных (в формате Mermaid.js).
- Docker-окружение: `docker compose up` поднимает проект с PostgreSQL.
- Тесты: `pytest` покрывает auth, RBAC, profile, security (is_active, token blacklist).
- Swagger доступен по `/api/docs/`.