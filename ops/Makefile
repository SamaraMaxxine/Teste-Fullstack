.PHONY: help build up down logs shell migrate test clean

help: ## Mostra esta mensagem de ajuda
	@echo "Comandos disponíveis:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

build: ## Constrói todas as imagens Docker
	docker-compose build

up: ## Inicia todos os serviços
	docker-compose up -d

down: ## Para todos os serviços
	docker-compose down

logs: ## Mostra os logs de todos os serviços
	docker-compose logs -f

logs-backend: ## Mostra os logs do backend
	docker-compose logs -f backend

logs-frontend: ## Mostra os logs do frontend
	docker-compose logs -f frontend

logs-db: ## Mostra os logs do banco de dados
	docker-compose logs -f db

shell-backend: ## Abre shell no container do backend
	docker-compose exec backend bash

shell-frontend: ## Abre shell no container do frontend
	docker-compose exec frontend sh

migrate: ## Executa migrações do Django
	docker-compose exec backend python manage.py migrate

makemigrations: ## Cria novas migrações do Django
	docker-compose exec backend python manage.py makemigrations

createsuperuser: ## Cria um superusuário do Django
	docker-compose exec backend python manage.py createsuperuser

test: ## Executa testes do backend
	docker-compose exec backend python -m pytest

test-frontend: ## Executa testes do frontend
	docker-compose exec frontend npm test

clean: ## Remove containers e volumes
	docker-compose down -v
	docker system prune -f

restart: ## Reinicia todos os serviços
	docker-compose restart

restart-backend: ## Reinicia o backend
	docker-compose restart backend

restart-frontend: ## Reinicia o frontend
	docker-compose restart frontend

status: ## Mostra status dos serviços
	docker-compose ps

setup: ## Configuração inicial completa
	@echo "Configurando ambiente..."
	@if [ ! -f .env ]; then cp env.example .env; echo "Arquivo .env criado. Configure as variáveis necessárias."; fi
	make build
	make up
	sleep 10
	make migrate
	@echo "Ambiente configurado! Acesse:"
	@echo "- Frontend: http://localhost:4200"
	@echo "- Backend: http://localhost:8000"
	@echo "- n8n: http://localhost:5678 (admin/admin123)"