# ADR 0001 — Arquitetura em camadas com repositórios por interface

- **Status:** aceito
- **Data:** 2026-11-30

## Contexto

O trabalho exige no mínimo 10 classes/arquivos e 20 métodos, além de testes
automatizados de unidade, integração e aceitação. Seis pessoas desenvolverão em
paralelo em menos de uma semana.

## Decisão

* Layout `src/` com camadas `domain` → `services` → `repositories` → `api`/`infra`.
* Serviços dependem de `typing.Protocol` (`repositories/interfaces.py`), não de SQLAlchemy.
* Composição das dependências centralizada em `api/dependencies.py` (FastAPI `Depends`).
* Data atual (`Relogio`) e parâmetros de negócio (`PoliticaBiblioteca`) injetados.

## Consequências

* ✅ Testes de unidade rápidos com repositórios *fake*, sem banco.
* ✅ M2 (domínio), M3 (API/persistência) e M4 (testes) trabalham em paralelo contra os mesmos contratos.
* ⚠️ Mapeamento entidade ↔ modelo ORM duplicado nos repositórios (custo aceito pela testabilidade).
