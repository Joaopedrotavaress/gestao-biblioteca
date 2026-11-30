# Changelog

Todas as mudanças relevantes deste projeto são documentadas neste arquivo.

O formato segue [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/)
e o projeto adota [Versionamento Semântico](https://semver.org/lang/pt-BR/).

## [Unreleased]

### Adicionado

- `scripts/release.py` para automatizar o processo de release (`status`, `preparar`, `tag`), com testes de unidade.

## [0.1.0] - 2026-11-30

### Adicionado

- Estrutura inicial do projeto em camadas (domínio, serviços, repositórios, API, infraestrutura).
- *Walking skeleton*: app factory, configuração via `pydantic-settings` e endpoint `GET /health`.
- Testes iniciais de unidade, integração, aceitação BDD (Gherkin em português) e desempenho (p95).
- Pipeline GitHub Actions com etapas de commit, aceitação e lançamento (GHCR + Render).
- Dockerfile multi-stage, `docker-compose.yml`, `Makefile` e configuração de pre-commit.
- Documentação: README, CONTRIBUTING, esqueleto do Plano de GC e ADRs.

[Unreleased]: https://github.com/gustavoprehl/gestao-biblioteca/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/gustavoprehl/gestao-biblioteca/releases/tag/v0.1.0
