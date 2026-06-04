# Стандарты кодирования

## Общие правила Django/DRF
- Использовать Class-Based Views (`APIView` или `ViewSet`) для чистоты архитектуры.
- Все входные и выходные данные валидируются строго через DRF `Serializers`.
- Бизнес-логику (генерация JWT, проверка матриц доступа) выносить в отдельные сервисные функции (например, `services.py`), не раздувая код вьюшек и моделей.
- Следовать PEP 8, использовать Type Hints (`typing`) для сигнатур методов.

## Безопасность
- Никогда не логировать (`print`, `logger`) пароли, токены или персональные данные.
- Все конфигурационные секреты (ключи БД, секреты JWT) должны браться из `os.environ` или `django.conf.settings`, а не хардкодиться.
- Не использовать встроенные `django.contrib.auth.models.Permission`. Переопределить `DEFAULT_AUTHENTICATION_CLASSES` и `DEFAULT_PERMISSION_CLASSES` в `settings.py` на наши кастомные классы.
- При ошибках аутентификации выбрасывать `rest_framework.exceptions.AuthenticationFailed` (DRF сам приведет к 401).
- При ошибках авторизации выбрасывать `rest_framework.exceptions.PermissionDenied` (DRF сам приведет к 403).