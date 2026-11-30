PYTHON ?= python
IMAGE  ?= gestao-biblioteca:local
PORT   ?= 8000

.PHONY: help install lint format typecheck test test-unit test-integration test-acceptance \
        coverage build docker-build docker-run run smoke clean

help: ## Lista os alvos disponíveis
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-18s %s\n", $$1, $$2}'

install: ## Instala o projeto com dependências de desenvolvimento e hooks
	$(PYTHON) -m pip install -e ".[dev]"
	pre-commit install

lint: ## ruff (lint + formatação) e mypy
	ruff check .
	ruff format --check .
	mypy

format: ## Formata o código
	ruff check --fix .
	ruff format .

typecheck: ## Somente mypy
	mypy

test-unit: ## Testes de unidade
	pytest -m unit

test-integration: ## Testes de integração
	pytest -m integration

test-acceptance: ## Testes de aceitação (use BASE_URL=http://... para servidor real)
	pytest -m acceptance

test: test-unit test-integration test-acceptance ## Todas as suítes

coverage: ## Unidade + integração com gate de cobertura (>= 70%)
	pytest -m "unit or integration" --cov --cov-report=term-missing --cov-report=html

build: ## Gera wheel e sdist em dist/
	$(PYTHON) -m build

docker-build: ## Build da imagem Docker
	docker build --build-arg GIT_SHA=$$(git rev-parse --short HEAD 2>/dev/null || echo local) -t $(IMAGE) .

docker-run: ## Sobe a imagem local na porta $(PORT)
	docker run --rm -p $(PORT):8000 $(IMAGE)

run: ## API em modo desenvolvimento com reload
	uvicorn biblioteca.main:create_app --factory --reload --port $(PORT)

smoke: ## Smoke test contra http://localhost:$(PORT)
	./scripts/smoke_test.sh http://localhost:$(PORT)

clean: ## Remove artefatos gerados
	rm -rf dist build .pytest_cache .mypy_cache .ruff_cache .coverage coverage.xml htmlcov reports
