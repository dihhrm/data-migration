BACKEND_DIR := backend
FRONTEND_DIR := frontend
VENV := $(BACKEND_DIR)/.venv

.PHONY: run makemigrations migrate api

run:
	@command -v uv >/dev/null 2>&1 || curl -LsSf https://astral.sh/uv/install.sh | sh
	@test -d $(VENV) || (cd $(BACKEND_DIR) && uv venv .venv)
	@cd $(BACKEND_DIR) && . .venv/bin/activate && uv pip install -r requirements.txt
	@cd $(FRONTEND_DIR) && npm install
	@( cd $(BACKEND_DIR) && . .venv/bin/activate && python manage.py runserver ) & \
	( cd $(FRONTEND_DIR) && npm run dev ) & \
	wait

makemigrations:
	cd $(BACKEND_DIR) && . .venv/bin/activate && python manage.py makemigrations

migrate:
	cd $(BACKEND_DIR) && . .venv/bin/activate && python manage.py migrate

api:
	@if command -v open >/dev/null 2>&1; then open http://localhost:8000/api/docs/; \
	elif command -v xdg-open >/dev/null 2>&1; then xdg-open http://localhost:8000/api/docs/; \
	else echo "Open http://localhost:8000/api/docs/ in your browser"; fi

process-migration:
	cd $(BACKEND_DIR) && . .venv/bin/activate && python manage.py process_migration

run-tests:
	cd $(BACKEND_DIR) && . .venv/bin/activate && pytest
