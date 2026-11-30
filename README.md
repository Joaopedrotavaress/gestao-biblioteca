# 📚 Gestão de Biblioteca — API REST

[![Pipeline](https://github.com/gustavoprehl/gestao-biblioteca/actions/workflows/pipeline.yml/badge.svg?branch=main)](https://github.com/gustavoprehl/gestao-biblioteca/actions/workflows/pipeline.yml)

Trabalho da disciplina **Gerência de Configuração e Evolução de Software** (PUC Minas).
API para gestão de livros, autores, usuários, empréstimos, reservas e multas, com
pipeline de implantação contínua: **commit → aceitação → lançamento**.

| Entregável | Onde está |
|---|---|
| Plano de Gerenciamento de Configuração | [`docs/plano-gc/`](docs/plano-gc/) (PDF gerado na release) |
| Script de implantação do pipeline | [`scripts/deploy.sh`](scripts/deploy.sh) + [`.github/workflows/pipeline.yml`](.github/workflows/pipeline.yml) |
| Slides da apresentação | [`docs/apresentacao/`](docs/apresentacao/) |
| Repositório zipado | anexado à GitHub Release `v1.0.0` |

## Equipe

| Membro | Papel |
|---|---|
| @gustavoprehl | M1 — Gerente de Configuração / Líder |
| @bacelete | M2 — Dev Backend: domínio e serviços |
| @ArtMix532 | M3 — Dev Backend: API e persistência |
| @MateusRodrigu | M4 — QA: testes de unidade e integração |
| @Joaopedrotavaress | M5 — QA: testes de aceitação |
| @kaiomayer | M6 — DevOps: Docker, CI/CD e implantação |

## Stack

Python 3.12 · FastAPI · SQLAlchemy 2 (SQLite; Postgres opcional) · Pydantic v2 ·
pytest / pytest-bdd / pytest-cov · ruff · mypy · pre-commit · Docker · GitHub Actions · GHCR · Render

## Arquitetura

Camadas com dependências apontando para dentro (o domínio não conhece framework nem banco):

```
api (FastAPI: rotas, schemas, DI)  ─┐
                                    ├─► services (casos de uso) ─► domain (entidades, VOs, regras)
infra (SQLAlchemy: engine, ORM) ◄───┘        │
        ▲                                    ▼
        └──── repositories/sqlalchemy ──► repositories/interfaces (Protocols)
```

* **Serviços dependem de Protocols** (`repositories/interfaces.py`) → testes de unidade usam repositórios *fake* em memória.
* **Composition root** em `api/dependencies.py` → testes de integração trocam provedores com `app.dependency_overrides`.
* **Relógio e política injetáveis** (`domain/politicas.py`) → regras de prazo/multa testáveis de forma determinística.

Decisões registradas em [`docs/adr/`](docs/adr/).

## Como rodar

```bash
# 1. ambiente
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pre-commit install --hook-type pre-commit --hook-type commit-msg

# 2. API em modo desenvolvimento → http://localhost:8000/docs
uvicorn biblioteca.main:create_app --factory --reload

# 3. testes
pytest -m unit
pytest -m integration
pytest -m acceptance                       # in-process
BASE_URL=http://localhost:8000 pytest -m acceptance   # contra um servidor real
pytest -m "unit or integration" --cov      # com gate de cobertura (≥ 70%)
```

Com Docker (sem instalar Python):

```bash
docker compose up --build          # http://localhost:8000/health
```

Atalhos no [`Makefile`](Makefile): `make install lint test-unit test-integration test-acceptance build docker-build run`.

> Enquanto o esqueleto está sendo implementado, endpoints ainda não prontos respondem **501 Not Implemented**.

## Pipeline de implantação

Arquivo: [`.github/workflows/pipeline.yml`](.github/workflows/pipeline.yml)

| Etapa | Quando | O que faz |
|---|---|---|
| **commit-stage** | todo push/PR na `main` | ruff + mypy → `python -m build` (wheel/sdist) → testes de unidade e integração com cobertura ≥ 70% → artefatos (wheel, cobertura, JUnit) |
| **acceptance-stage** | push na `main` e tags | build da imagem Docker → sobe container → aguarda healthcheck → `pytest -m acceptance` (BDD + p95 < 500 ms) contra o container |
| **release-stage** | push na `main` e tags `vX.Y.Z` (environment `production`) | publica a **mesma imagem** testada no GHCR (`sha`, `latest`, `vX.Y.Z`) → `scripts/deploy.sh` (Render) → `scripts/smoke_test.sh` → GitHub Release (em tags) |

### Secrets e variáveis a configurar

Em **Settings → Secrets and variables → Actions**:

| Nome | Tipo | Descrição |
|---|---|---|
| `RENDER_DEPLOY_HOOK_URL` | Secret | Deploy hook do serviço no Render (`https://api.render.com/deploy/srv-...?key=...`) |
| `RENDER_APP_URL` | Variable | URL pública do serviço (ex.: `https://gestao-biblioteca.onrender.com`) |

`GITHUB_TOKEN` é fornecido automaticamente (push no GHCR e criação de releases).
Enquanto `RENDER_DEPLOY_HOOK_URL` não existir, o pipeline publica a imagem e **pula** o deploy com um aviso.

### Configurando o Render (plano free)

1. Após o primeiro pipeline verde na `main`, abra **GitHub → seu perfil → Packages → gestao-biblioteca → Package settings** e mude a visibilidade para **Public** (o Render precisa baixar a imagem).
2. No Render: **New → Web Service → Existing Image** → `ghcr.io/gustavoprehl/gestao-biblioteca:latest`.
3. Instance type **Free**; região mais próxima; em **Advanced**: Health Check Path = `/health`; env var `APP_ENV=production`.
4. Após criar, em **Settings → Deploy Hook**, copie a URL → secret `RENDER_DEPLOY_HOOK_URL`.
5. Copie a URL pública do serviço → variável `RENDER_APP_URL`.
6. (Opcional) **GitHub → Settings → Environments → production** → *Required reviewers* para aprovação manual.

> O plano free hiberna após inatividade: o primeiro acesso pode levar ~1 min (o smoke test já espera por isso).
> O SQLite no Render é efêmero — os dados são recriados a cada deploy (adequado para demonstração).

### Implantação local (alternativa)

```bash
docker compose up -d --build && ./scripts/smoke_test.sh http://localhost:8000
```

## Requisitos mínimos do trabalho

<!-- requisitos:inicio -->
| Requisito | Exigido | Atual | Situação |
|---|---|---|---|
| Arquivos `.py` em `src/` | ≥ 10 (classes **ou** arquivos) | 46 | ✔ |
| Classes | ≥ 10 (classes **ou** arquivos) | 62 | ✔ |
| Métodos/funções (total) | ≥ 20 | 145 | ✔ |
| Métodos/funções **implementados** | ≥ 20 | 25 | ✔ |
| Testes automatizados | sim | unidade · integração · aceitação (BDD + desempenho) | ✔ |

_Gerado por `python scripts/contar_requisitos.py --atualizar-readme`. Stubs (`raise NotImplementedError`) e contratos de `Protocol` não contam como implementados._
<!-- requisitos:fim -->

## Contribuindo

Veja [CONTRIBUTING.md](CONTRIBUTING.md) (GitHub Flow, Conventional Commits, SemVer).
Histórico de versões em [CHANGELOG.md](CHANGELOG.md).

## Licença

[MIT](LICENSE)
