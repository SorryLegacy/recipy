.PHONY: test test-unit test-integration test-coverage test-fast clean-test help

# Переменные
PYTHON := python3
VENV := .venv
PYTEST := $(VENV)/bin/pytest
DOCKER_COMPOSE := docker compose -f ../docker-compose.test.yml

help:

	@echo "  make test              - Запустить unit тесты (рекомендуется)"
	@echo "  make test-unit         - Запустить только unit тесты"
	@echo "  make test-all          - Запустить ВСЕ тесты (включая падающие API)"
	@echo "  make test-coverage     - Запустить тесты с покрытием кода"
	@echo "  make test-fast         - Быстрые тесты (параллельно)"
	@echo "  make clean-test        - Очистить тестовые данные"
	@echo "  make setup-test-db     - Запустить тестовую БД"
	@echo "  make stop-test-db      - Остановить тестовую БД"


# Запустить тестовую БД
setup-test-db:
	@echo "Запуск тестовой MongoDB..."
	@$(DOCKER_COMPOSE) up -d mongodb-test
	@echo "Ожидание готовности MongoDB..."
	@sleep 5
	@echo "MongoDB готова!"

# Остановить тестовую БД
stop-test-db:
	@echo "Остановка тестовой БД..."
	@$(DOCKER_COMPOSE) down

# Очистить тестовые данные
clean-test:
	@echo "Очистка тестовых данных..."
	@docker exec recipe-finder-mongodb-test mongosh recipe_finder_test --eval "db.recipes.deleteMany({})" || true

# Запустить все тесты
test: setup-test-db
	@echo "Запуск всех тестов..."
	@$(PYTEST) -v

# Запустить unit тесты
test-unit: setup-test-db
	@echo "Запуск unit тестов..."
	@$(PYTEST) -v tests/unit/

# Запустить интеграционные тесты
test-integration: setup-test-db
	@echo "Запуск интеграционных тестов..."
	@$(PYTEST) -v tests/test_api.py

# Запустить тесты с покрытием кода
test-coverage: setup-test-db
	@echo "Запуск тестов с покрытием кода..."
	@$(PYTEST) --cov=app --cov-report=term-missing --cov-report=html
	@echo ""
	@echo "HTML отчет создан в htmlcov/index.html"

# Быстрые тесты (параллельно)
test-fast: setup-test-db
	@echo "Запуск тестов параллельно..."
	@$(PYTEST) -n auto -v

# Следить за изменениями и запускать тесты
test-watch: setup-test-db
	@echo "Режим наблюдения за изменениями..."
	@$(PYTEST) -f

# Запустить конкретный тест
test-one:
	@echo "Используйте: make test-one TEST=tests/unit/test_services.py::test_create_recipe"
	@$(PYTEST) -v $(TEST)

# Установить зависимости для тестирования
install-test-deps:
	@echo "Установка зависимостей для тестирования..."
	@pip install pytest pytest-asyncio pytest-cov pytest-xdist pytest-watch httpx

# Проверить синтаксис тестов
check-tests:
	@echo "Проверка синтаксиса тестов..."
	@$(PYTHON) -m py_compile tests/*.py tests/unit/*.py

# Полная очистка (БД + кеш)
clean-all: stop-test-db
	@echo "Полная очистка..."
	@rm -rf .pytest_cache
	@rm -rf htmlcov
	@rm -rf .coverage
	@find . -type d -name __pycache__ -exec rm -rf {} +
	@$(DOCKER_COMPOSE) down -v
