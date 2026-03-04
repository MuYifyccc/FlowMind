POETRY_RUN=poetry run

init:
	poetry install

dev:
	$(POETRY_RUN) flask --app flowmind.backend.app:create_app run --host 0.0.0.0 --port 8000

worker:
	$(POETRY_RUN) celery -A flowmind.backend.tasks.execute.celery worker -l info

format:
	$(POETRY_RUN) black flowmind
	$(POETRY_RUN) ruff check flowmind --fix

test:
	$(POETRY_RUN) pytest

up:
	docker-compose up --build

down:
	docker-compose down

