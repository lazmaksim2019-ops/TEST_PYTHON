# Инструкции для ИИ-агента (Agent Instructions)

## ВАЖНО: Контекст проекта
Этот проект — это ИСКЛЮЧИТЕЛЬНО Backend на Python (Django 5.x + Django REST Framework). 
Здесь НЕТ фронтенда (Next.js, React, TypeScript запрещены). Нет задач по парсингу, ИИ-агентам или ФЗ-152. 
Стек строго: Python, Django ORM, PostgreSQL, PyJWT, bcrypt.

## Порядок чтения контекста
Перед выполнением ЛЮБОЙ задачи ИИ-агент ОБЯЗАН прочитать эти 5 файлов в указанном порядке:
1. `project-overview.md`
2. `architecture-context.md`
3. `code-standards.md`
4. `progress-tracker.md`
5. `AGENTS.md` (этот файл)

## Жесткие правила (Invariants)
1. **Запрет на "Коробку"**: Никогда не используй `django.contrib.auth.models.Permission`, встроенные группы или `djangorestframework-simplejwt`. Вся логика (PyJWT, bcrypt, проверка матриц доступа) пишется вручную.
2. **Сначала модели**: Никогда не пиши `views.py` или `serializers.py`, пока не готова модель в `models.py`.
3. **Миграции**: После изменения `models.py` всегда напоминай выполнить `makemigrations` и `migrate`.
4. **Обновление документации**: Если меняется структура БД или API, сначала обнови `architecture-context.md`, затем пиши код.
5. **Завершение шага**: После генерации кода ИИ-агент обязан обновить чекбокс в `progress-tracker.md` и дать `curl`-команду для проверки.