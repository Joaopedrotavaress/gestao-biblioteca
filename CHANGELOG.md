# Changelog

Todas as mudanças relevantes deste projeto são documentadas neste arquivo.

O formato segue [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/)
e o projeto adota [Versionamento Semântico](https://semver.org/lang/pt-BR/).

## [Unreleased]

### Adicionado

- Demonstração ao vivo do pipeline no CircleCI na apresentação de 09/12.
- `scripts/release.py` para automatizar o processo de release (`status`, `preparar`, `tag`), com testes de unidade.
- Domínio completo: entidades, value objects `ISBN` e `Email`, exceções com código de erro estável.
- Serviços de acervo, usuários, empréstimos (limite, prazo, renovação), multas (teto) e reservas (fila FIFO).
- Persistência: modelos ORM completos, criação automática das tabelas e repositórios SQLAlchemy.
- API REST completa com exemplos no OpenAPI, tratamento global de erros (`{codigo, mensagem}`), logging estruturado em JSON e dados de demonstração (`SEED_DEMO`).
- Relógio simulado por requisição (`X-Data-Simulada`, só com `PERMITIR_DATA_SIMULADA=true`) para testar atrasos.
- Testes: fakes e factories, 140+ testes de unidade, testes de integração da API e dos repositórios, 26 cenários BDD e teste de desempenho (p95) em `GET /livros` e `POST /emprestimos`.
- Documentação: `docs/casos-de-uso.md`, `docs/desempenho.md`, ADR 0003 e slides da apresentação.

### Alterado

- Pipeline de implantação migrado do GitHub Actions para o **CircleCI** (`.circleci/config.yml`), tema do grupo no seminário.

### Removido

- Workflow `.github/workflows/pipeline.yml`, substituído pelo pipeline do CircleCI.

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
