.PHONY: help install dev build up down logs clean proto test

help: ## Show this help message
	@echo "AuraFlow - Smart Traffic Management System"
	@echo "Available commands:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

install: ## Install dependencies
	cd backend && pip install -r requirements.txt
	@echo "Dependencies installed"

dev: ## Start development environment
	docker-compose up -d
	@echo "Development environment started"
	@echo "API: http://localhost:8000"
	@echo "Docs: http://localhost:8000/docs"

build: ## Build Docker images
	docker-compose build

up: ## Start all services
	docker-compose up -d

down: ## Stop all services
	docker-compose down

logs: ## Show logs
	docker-compose logs -f backend

clean: ## Clean up containers and volumes
	docker-compose down -v
	docker system prune -f

proto: ## Generate Python code from .proto files
	cd backend && python scripts/generate_proto.py

test: ## Run tests
	cd backend && pytest

db-init: ## Initialize database (run migrations)
	cd backend && alembic upgrade head

db-migration: ## Create new migration
	cd backend && alembic revision --autogenerate -m "$(msg)"

