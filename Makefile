.PHONY: help install install-backend install-frontend dev dev-backend dev-frontend build clean

help:
	@echo "CodeSentinel AI - Development Commands"
	@echo ""
	@echo "Usage: make [command]"
	@echo ""
	@echo "Commands:"
	@echo "  install          Install all dependencies"
	@echo "  install-backend  Install backend dependencies"
	@echo "  install-frontend Install frontend dependencies"
	@echo "  dev              Run both backend and frontend"
	@echo "  dev-backend      Run backend only"
	@echo "  dev-frontend     Run frontend only"
	@echo "  build            Build frontend for production"
	@echo "  clean            Remove generated files"

install: install-backend install-frontend

install-backend:
	cd backend && python -m venv venv && \
	. venv/bin/activate && \
	pip install -r requirements.txt

install-frontend:
	cd frontend && npm install

dev-backend:
	cd backend && . venv/bin/activate && \
	uvicorn app.main:app --reload --port 8000

dev-frontend:
	cd frontend && npm run dev

dev:
	@echo "Starting backend and frontend..."
	@echo "Run 'make dev-backend' in one terminal"
	@echo "Run 'make dev-frontend' in another terminal"

build:
	cd frontend && npm run build

clean:
	rm -rf backend/venv
	rm -rf backend/__pycache__
	rm -rf backend/app/__pycache__
	rm -rf backend/*.db
	rm -rf frontend/node_modules
	rm -rf frontend/dist
