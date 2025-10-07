# Recipe Finder - Backend Service

FastAPI backend service для управления рецептами с MongoDB и Keycloak аутентификацией.

## Быстрый старт

### Запуск через Docker Compose (рекомендуется)

```bash
# Из корневой директории проекта
docker-compose up -d
```

Сервис будет доступен по адресу: http://localhost:8000

### Запуск для разработки

```bash
# Установка зависимостей
uv sync

# Активация виртуального окружения
source .venv/bin/activate

# Копирование переменных окружения
cp env.example .env

# Запуск сервера
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Запуск тестов

```bash
# Все тесты
make test

# Юнит-тесты
make test-unit

# Интеграционные тесты
make test-integration

# С покрытием
make test-coverage

# Запуск тестовой MongoDB (автоматически при make test)
make mongodb-test-up
```

## Пользователи и права

При запуске с Keycloak автоматически создаются тестовые пользователи:

### Роли

| Роль   | Описание                                          | Разрешения                                      |
|--------|---------------------------------------------------|-------------------------------------------------|
| `user` | Базовая роль для аутентифицированных пользователей | Просмотр рецептов, создание, редактирование своих |
| `admin`| Административная роль                             | Полный доступ, удаление любых рецептов          |

### Тестовые пользователи

| Username | Password      | Email              | Роль    | Описание          |
|----------|---------------|--------------------|---------|-------------------|
| `user1`  | `Password123!`| user1@example.com  | `user`  | Обычный пользователь |
| `admin1` | `Password123!`| admin1@example.com | `admin` | Администратор     |

### Разрешения по эндпоинтам

| Эндпоинт                    | Публичный | User | Admin |
|-----------------------------|-----------|------|-------|
| `GET /api/recipes`          | ✅         | ✅    | ✅     |
| `GET /api/recipes/{id}`     | ✅         | ✅    | ✅     |
| `POST /api/recipes`         | ❌         | ✅    | ✅     |
| `PUT /api/recipes/{id}`     | ❌         | ✅*   | ✅     |
| `DELETE /api/recipes/{id}`  | ❌         | ❌    | ✅     |
| `GET /api/recipes/meta/*`   | ✅         | ✅    | ✅     |

*User может редактировать только свои рецепты

## API Документация

### Автодокументация

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- OpenAPI Schema: http://localhost:8000/openapi.json

### Основные эндпоинты

#### Рецепты

```http
GET    /api/recipes          # Список рецептов с фильтрацией
POST   /api/recipes          # Создать рецепт (требуется auth: user/admin)
GET    /api/recipes/{id}     # Получить рецепт по ID
PUT    /api/recipes/{id}     # Обновить рецепт (требуется auth: user/admin)
DELETE /api/recipes/{id}     # Удалить рецепт (требуется auth: admin)
```

#### Метаданные

```http
GET /api/recipes/meta/cuisines     # Список всех кухонь
GET /api/recipes/meta/ingredients  # Список всех ингредиентов
GET /api/recipes/meta/count        # Количество рецептов
```

#### Поиск и фильтрация

```http
# Поиск
GET /api/recipes?q=chocolate

# Фильтрация
GET /api/recipes?cuisine=Italian
GET /api/recipes?difficulty=easy
GET /api/recipes?cooking_time_min=10&cooking_time_max=30
GET /api/recipes?include=tomato,basil
GET /api/recipes?exclude=nuts
GET /api/recipes?tags=vegan,quick

# Пагинация
GET /api/recipes?skip=0&limit=20
```

### Примеры использования

#### Создание рецепта

```bash
curl -X POST http://localhost:8000/api/recipes \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "title": "Pasta Carbonara",
    "ingredients": ["pasta", "eggs", "bacon", "parmesan"],
    "preparation": "1. Boil pasta\n2. Fry bacon\n3. Mix with eggs and cheese",
    "cooking_time": 20,
    "difficulty": "medium",
    "cuisine": "Italian",
    "servings": 4,
    "tags": ["pasta", "quick"]
  }'
```

#### Получение списка рецептов

```bash
curl http://localhost:8000/api/recipes
```

#### Поиск рецептов

```bash
curl "http://localhost:8000/api/recipes?q=chocolate&difficulty=easy"
```

## Переменные окружения

Создайте файл `.env` на основе `env.example`:

```bash
# MongoDB
MONGODB_URL=mongodb://mongodb:27017
DATABASE_NAME=recipe_finder

# API Server
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=False

# CORS
CORS_ORIGINS=http://localhost:3000,http://frontend:80

# Logging
LOG_LEVEL=INFO

# Keycloak (опционально)
KEYCLOAK_URL=http://keycloak:8080
KEYCLOAK_REALM=recipe-finder
KEYCLOAK_CLIENT_ID=recipe-finder-client
KEYCLOAK_CLIENT_SECRET=your-client-secret

# Keycloak Admin (для инициализации)
KEYCLOAK_ADMIN=admin
KEYCLOAK_ADMIN_PASSWORD=admin123
```

## Структура проекта

```
recipe/
├── app/
│   ├── __init__.py
│   ├── auth.py                 # Keycloak аутентификация
│   ├── database.py             # MongoDB подключение
│   ├── dependencies.py         # FastAPI зависимости
│   ├── keycloak_admin.py       # Управление Keycloak (создание пользователей)
│   ├── models.py               # Pydantic модели
│   ├── routes.py               # API роуты
│   ├── services.py             # Бизнес-логика
│   ├── interfaces/
│   │   └── repository.py       # Интерфейс репозитория
│   └── repositories/
│       └── recipe_repository.py # MongoDB репозиторий
├── tests/
│   ├── conftest.py             # Pytest fixtures
│   ├── test_api.py             # Интеграционные тесты
│   └── unit/
│       ├── test_services.py    # Тесты сервисов
│       └── test_repositories.py # Тесты репозиториев
├── main.py                     # Точка входа FastAPI
├── Dockerfile                  # Docker образ
├── Makefile                    # Команды для разработки
├── pyproject.toml              # Зависимости и настройки
└── uv.lock                     # Lock-файл зависимостей
```

## Makefile команды

```bash
# Разработка
make install        # Установка зависимостей
make dev           # Запуск в режиме разработки
make format        # Форматирование кода
make lint          # Проверка кода

# Тестирование
make test          # Все тесты
make test-unit     # Только юнит-тесты
make test-integration  # Только интеграционные тесты
make test-coverage # Тесты с покрытием
make test-watch    # Тесты в watch режиме

# MongoDB
make mongodb-test-up    # Запуск тестовой MongoDB
make mongodb-test-down  # Остановка тестовой MongoDB
make mongodb-test-logs  # Логи тестовой MongoDB

# Docker
make docker-build  # Сборка Docker образа
make docker-run    # Запуск в Docker
```

## Модели данных

### Recipe

```python
{
    "id": "uuid",                    # UUID рецепта
    "title": "string",               # Название (обязательно)
    "ingredients": ["string"],       # Список ингредиентов (обязательно, мин. 1)
    "preparation": "string",         # Инструкция (обязательно, мин. 10 символов)
    "cooking_time": int,             # Время в минутах (обязательно, > 0)
    "difficulty": "easy|medium|hard", # Сложность (обязательно)
    "cuisine": "string",             # Кухня (обязательно)
    "servings": int,                 # Количество порций (опционально)
    "tags": ["string"],              # Теги (опционально)
    "image_url": "string",           # URL изображения (опционально)
    "created_at": "datetime",        # Дата создания
    "updated_at": "datetime"         # Дата обновления
}
```

### RecipeCreate (для POST)

Все поля кроме `id`, `created_at`, `updated_at`

### RecipeUpdate (для PUT)

Все поля опциональны

### RecipeFilter (query параметры)

```python
{
    "cuisine": "string",             # Фильтр по кухне
    "difficulty": "easy|medium|hard", # Фильтр по сложности
    "cooking_time_min": int,         # Минимальное время
    "cooking_time_max": int,         # Максимальное время
    "include_ingredients": ["string"], # Должны содержать
    "exclude_ingredients": ["string"], # Не должны содержать
    "tags": ["string"],              # Фильтр по тегам
    "skip": int,                     # Пагинация: пропустить
    "limit": int                     # Пагинация: лимит
}
```

## Технологии

- **FastAPI** 0.115.5 - Веб-фреймворк
- **MongoDB** + **Motor** - База данных + async драйвер
- **Pydantic** 2.x - Валидация данных
- **Keycloak** - Аутентификация и авторизация
- **pytest** + **pytest-asyncio** - Тестирование
- **uv** - Управление зависимостями

## Разработка

### Добавление новых зависимостей

```bash
# Добавить зависимость
uv add <package>

# Добавить dev зависимость
uv add --dev <package>

# Обновить все зависимости
uv lock --upgrade
```

### Создание миграций

MongoDB не требует миграций, но индексы настраиваются в `mongodb-init.js`:

```javascript
// Индексы создаются автоматически при инициализации
db.recipes.createIndex({ "id": 1 }, { unique: true });
db.recipes.createIndex({ "cuisine": 1 });
db.recipes.createIndex({ "created_at": -1 });
```

### Keycloak инициализация

При первом запуске автоматически создаются:

1. **Realm**: `recipe-finder`
2. **Client**: `recipe-finder-client`
3. **Роли**: `user`, `admin`
4. **Пользователи**: `user1` (user), `admin1` (admin)
5. **Client Scopes**: protocol mappers для username, email, roles

Код инициализации: `app/keycloak_admin.py`

## Логирование

Логи настроены через стандартный Python logging:

```python
# В коде
import logging
logger = logging.getLogger(__name__)
logger.info("Some message")
logger.error("Error message")
```

Уровень логирования настраивается через `LOG_LEVEL` в `.env`

## Troubleshooting

### MongoDB не подключается

```bash
# Проверьте что MongoDB запущена
docker ps | grep mongo

# Проверьте логи
docker logs mongodb

# Проверьте переменную MONGODB_URL в .env
```

### Тесты падают

```bash
# Убедитесь что тестовая MongoDB запущена
make mongodb-test-up

# Очистите кеш pytest
rm -rf .pytest_cache
rm -rf app/__pycache__ tests/__pycache__

# Запустите тесты с verbose
pytest -v
```

### Keycloak не инициализируется

```bash
# Проверьте что Keycloak запущен
docker ps | grep keycloak

# Проверьте логи
docker logs keycloak

# Проверьте доступность
curl http://localhost:8080
```

## Лицензия

MIT