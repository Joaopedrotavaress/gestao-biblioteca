---
title: "Plano de Gerenciamento de Configuração"
subtitle: "API de Gestão de Biblioteca — Gerência de Configuração e Evolução de Software (PUC Minas)"
date: "Dezembro de 2026"
lang: pt-BR
---

<!--
  Este plano é um ITEM DE CONFIGURAÇÃO (IC-DOC-01): alterações seguem o fluxo de PR e,
  após a baseline B1, exigem Solicitação de Mudança.
  Gerar PDF: ./scripts/gerar_entregaveis.sh  (ou o workflow "entregaveis" no GitHub Actions)
-->

# Histórico de revisões

| Versão | Data | Autor | Descrição |
|---|---|---|---|
| 0.1 | 30/11/2026 | @gustavoprehl | Esqueleto do plano (estrutura de seções) |
| 1.0 | 30/11/2026 | @gustavoprehl | Primeira versão completa (issue #6) |
| 1.1 | 06/12/2026 | @Joaopedrotavaress | Pipeline migrado para o CircleCI (ADR 0003); requisito não funcional e simulação de atraso na seção 9 |

# 1. Introdução

## 1.1 Propósito

Este documento define **como a configuração do sistema "Gestão de Biblioteca" é
identificada, controlada, registrada e auditada** durante todo o ciclo de vida do
trabalho. Ele estabelece os papéis da equipe, as ferramentas, os itens de configuração
(ICs), as baselines, o processo de controle de mudanças, a política de branches e de
versionamento, o pipeline de implantação e as auditorias que garantem que o que é
entregue corresponde ao que foi planejado.

## 1.2 Escopo

**Dentro do escopo:**

* o código-fonte da API REST de gestão de biblioteca (livros, autores, usuários,
  empréstimos, reservas e multas), escrita em Python 3.12 com FastAPI;
* os testes automatizados (unidade, integração e aceitação funcional e não funcional);
* a infraestrutura como código: `Dockerfile`, `docker-compose.yml`, configuração do
  CircleCI e scripts de implantação;
* a documentação: README, CONTRIBUTING, CHANGELOG, ADRs, este plano e a apresentação;
* os artefatos gerados: wheel/sdist, imagem Docker, PDF do plano e zip do repositório.

**Fora do escopo:** interface gráfica (front-end), autenticação de usuários, alta
disponibilidade e persistência durável em produção (o plano gratuito do Render usa
disco efêmero — ver ADR 0002).

**Entregáveis da disciplina:**

| Entregável | Origem | Geração |
|---|---|---|
| Plano de GC (PDF) | `docs/plano-gc/README.md` | `scripts/gerar_entregaveis.sh` / workflow `entregaveis` |
| Repositório zipado | tag `v1.0.0` | `git archive` (mesmo script/workflow) |
| Script de implantação do pipeline | `scripts/deploy.sh` + `.circleci/config.yml` | versionados |
| Slides (PDF, até 10 min) | `docs/apresentacao/` | issue #26 |

## 1.3 Definições e siglas

| Sigla / termo | Significado |
|---|---|
| GC | Gerência de Configuração |
| IC | Item de Configuração — artefato sob controle de versão e de mudanças |
| Baseline | Conjunto de ICs revisado e aprovado em um ponto do tempo, base para evoluções futuras |
| CCB | *Change Control Board* — comitê que avalia Solicitações de Mudança |
| SM | Solicitação de Mudança (template `change-request` no GitHub) |
| PR | *Pull Request* |
| CI/CD | Integração Contínua / Entrega (Implantação) Contínua |
| GHCR | GitHub Container Registry — registro das imagens Docker |
| SemVer | Versionamento Semântico (`MAJOR.MINOR.PATCH`) |
| BDD | *Behavior-Driven Development* — cenários em Gherkin |

## 1.4 Referências

* PRESSMAN, R. S.; MAXIM, B. R. *Engenharia de Software: uma abordagem profissional*. 9. ed. AMGH, 2021.
* SOMMERVILLE, I. *Engenharia de Software*. 10. ed. Pearson, 2019. Cap. 25 — Gerenciamento de configuração.
* HUMBLE, J.; FARLEY, D. *Entrega Contínua*. Bookman, 2014.
* IEEE Std 828-2012 — *Configuration Management in Systems and Software Engineering*.
* Semantic Versioning 2.0.0 — <https://semver.org/lang/pt-BR/>
* Keep a Changelog 1.1.0 — <https://keepachangelog.com/pt-BR/1.1.0/>
* Conventional Commits 1.0.0 — <https://www.conventionalcommits.org/pt-br/v1.0.0/>
* CircleCI — *Configuration reference* — <https://circleci.com/docs/configuration-reference/>

## 1.5 Visão geral

Este plano segue o modelo de Plano de Gerenciamento de Configuração do RUP indicado na
disciplina, com as seções reorganizadas em uma numeração única. A correspondência é:

| Seção do modelo (RUP) | Onde está neste plano |
|---|---|
| 1. Introdução (propósito, escopo, definições, referências, visão geral) | Seção 1 |
| 2.1 Organização, responsabilidades e interfaces | Seção 2 |
| 2.2 Ferramentas, ambiente e infraestrutura | Seção 3 |
| 3.1.1 Métodos de identificação | Seção 4 |
| 3.1.2 Linhas de base do projeto | Seção 5 |
| 3.2 Configuração e controle de mudança (processo e CCB) | Seções 6 e 7 |
| 3.3.1 Armazenamento de mídia e processo de release | Seções 8 e 9 |
| 3.3.2 Relatórios e auditorias | Seções 10 e 11 |
| 4. Marcos | Seção 12 |
| 5. Treinamento e recursos | Seção 13 |
| 6. Controle de software do subcontratante e do fornecedor | Seção 14 |

# 2. Papéis e responsabilidades

| Membro | Papel | Responsabilidades | ICs sob sua guarda |
|---|---|---|---|
| @gustavoprehl (M1) | Gerente de Configuração / Líder | Manter este plano; presidir o CCB; definir e fazer cumprir as políticas de branch, commit e versionamento; criar tags e releases; conduzir auditorias; gerar os entregáveis | `docs/plano-gc/`, `CHANGELOG.md`, `CONTRIBUTING.md`, `.github/CODEOWNERS`, `.github/ISSUE_TEMPLATE/`, tags `vX.Y.Z` |
| @bacelete (M2) | Dev Backend — domínio e serviços | Entidades, value objects, regras de negócio e casos de uso | `src/biblioteca/domain/`, `src/biblioteca/services/`, `docs/casos-de-uso.md` |
| @ArtMix532 (M3) | Dev Backend — API e persistência | Rotas REST, schemas, injeção de dependências, ORM e repositórios | `src/biblioteca/api/`, `src/biblioteca/infra/`, `src/biblioteca/repositories/` |
| @MateusRodrigu (M4) | QA — unidade e integração | Fixtures e fakes, testes de unidade e integração, gate de cobertura | `tests/unit/`, `tests/integration/`, `tests/conftest.py` |
| @Joaopedrotavaress (M5) | QA — aceitação | Cenários BDD, steps contra o container, teste não funcional, apresentação | `tests/acceptance/`, `docs/apresentacao/` |
| @kaiomayer (M6) | DevOps | Docker, pipeline de CI/CD, implantação no Render | `.circleci/`, `.github/workflows/`, `Dockerfile`, `docker-compose.yml`, `scripts/` |

A responsabilidade pelos ICs é aplicada automaticamente pelo arquivo `.github/CODEOWNERS`:
o dono da área é solicitado como revisor sempre que um PR altera arquivos dela.

**Composição do CCB:** Gerente de Configuração (M1, voto de desempate) + o dono da área
afetada pela mudança. Mudanças que afetam mais de uma área envolvem todos os donos.

# 3. Ferramentas e ambiente

| Finalidade | Ferramenta | Uso no projeto |
|---|---|---|
| Controle de versão | Git + GitHub | Repositório `gustavoprehl/gestao-biblioteca` (público) |
| Rastreamento de tarefas | GitHub Issues + Milestones | Uma issue por tarefa; 4 milestones até a entrega |
| Quadro de acompanhamento | GitHub Projects (Kanban) | Colunas Backlog / To Do / In Progress / Review / Done |
| Revisão de código | Pull Requests + CODEOWNERS | 1 aprovação antes do merge |
| Integração e entrega contínua | CircleCI | `.circleci/config.yml` (commit → aceitação → lançamento) |
| Geração dos entregáveis | GitHub Actions | `entregaveis.yml` (PDF do plano e zip na Release) |
| Registro de artefatos | GHCR | Imagens `sha-<commit>`, `latest`, `vX.Y.Z` |
| Implantação | Render (plano free) + Docker Compose (local) | Serviço web baseado em imagem, acionado por deploy hook |
| Linguagem e framework | Python 3.12, FastAPI, SQLAlchemy 2, Pydantic v2 | Aplicação |
| Empacotamento | `pyproject.toml` + hatchling, `python -m build` | Wheel e sdist |
| Qualidade estática | ruff (lint e formatação), mypy (strict) | Etapa de commit e pre-commit |
| Testes | pytest, pytest-cov, pytest-bdd, httpx | Unidade, integração, aceitação |
| Hooks locais | pre-commit (inclui validação de Conventional Commits) | Antes de cada commit |
| Atualização de dependências | Dependabot | PRs semanais para pip, Actions e Docker |
| Documentação | Markdown + pandoc | Este plano e os ADRs |

# 4. Identificação dos itens de configuração

## 4.1 Lista de ICs

| ID | Item | Localização | Tipo | Responsável |
|---|---|---|---|---|
| IC-SRC-01 | Domínio (entidades, VOs, políticas, exceções) | `src/biblioteca/domain/` | Código | M2 |
| IC-SRC-02 | Serviços (casos de uso) | `src/biblioteca/services/` | Código | M2 |
| IC-SRC-03 | Repositórios (interfaces e SQLAlchemy) | `src/biblioteca/repositories/` | Código | M3 |
| IC-SRC-04 | API (rotas, schemas, dependências) | `src/biblioteca/api/` | Código | M3 |
| IC-SRC-05 | Infraestrutura (banco, ORM) | `src/biblioteca/infra/` | Código | M3 |
| IC-SRC-06 | Configuração e app factory | `src/biblioteca/config.py`, `main.py`, `__init__.py` | Código | M3 / M1 (versão) |
| IC-TST-01 | Testes de unidade | `tests/unit/` | Teste | M4 |
| IC-TST-02 | Testes de integração | `tests/integration/` | Teste | M4 |
| IC-TST-03 | Testes de aceitação (BDD e desempenho) | `tests/acceptance/` | Teste | M5 |
| IC-BLD-01 | Definição do pacote e dependências | `pyproject.toml` | Build | M1 / M6 |
| IC-BLD-02 | Imagem de execução | `Dockerfile`, `.dockerignore` | Build | M6 |
| IC-BLD-03 | Implantação local | `docker-compose.yml`, `.env.example` | Build | M6 |
| IC-CI-01 | Pipeline de implantação | `.circleci/config.yml` | CI/CD | M6 |
| IC-CI-02 | Geração de entregáveis | `.github/workflows/entregaveis.yml` | CI/CD | M1 |
| IC-CI-03 | Scripts de implantação e smoke test | `scripts/deploy.sh`, `scripts/smoke_test.sh` | CI/CD | M6 |
| IC-CI-04 | Hooks de qualidade e Dependabot | `.pre-commit-config.yaml`, `.github/dependabot.yml` | CI/CD | M6 |
| IC-DOC-01 | Plano de GC | `docs/plano-gc/` | Documento | M1 |
| IC-DOC-02 | Registros de decisão de arquitetura | `docs/adr/` | Documento | M1 / todos |
| IC-DOC-03 | README, CONTRIBUTING, CHANGELOG, LICENSE | raiz | Documento | M1 |
| IC-DOC-04 | Templates de issue/PR e CODEOWNERS | `.github/` | Processo | M1 |
| IC-DOC-05 | Apresentação | `docs/apresentacao/` | Documento | M5 |

Itens **derivados** (gerados a partir dos ICs, não editados à mão e não versionados no
Git): wheel/sdist (`dist/`), relatórios de cobertura e JUnit, imagens Docker no GHCR,
PDF do plano e zip do repositório. Eles são identificados pelo commit e pela tag de
origem e ficam anexados ao run do pipeline ou à GitHub Release.

## 4.2 Convenções de nomenclatura

* **Arquivos Python:** `snake_case`, em português, nomeados pelo conceito (`emprestimo_service.py`).
* **Branches:** `<tipo>/<nº-issue>-<descricao-curta>` — ex.: `feature/12-servico-emprestimo`.
* **Commits:** Conventional Commits — ex.: `feat(emprestimo): bloquear usuário com multa`.
* **Tags:** `vMAJOR.MINOR.PATCH` — ex.: `v1.0.0`.
* **Imagens:** `ghcr.io/gustavoprehl/gestao-biblioteca:{sha-<7 dígitos>|latest|vX.Y.Z}`.
* **ADRs:** `docs/adr/NNNN-titulo-em-kebab-case.md`.
* **Referência a tarefas no código:** `# TODO(#<nº-issue>): descrição`.

# 5. Baselines

Uma baseline é marcada por uma **tag anotada** no Git e corresponde a uma GitHub Release
e a uma imagem `vX.Y.Z` no GHCR.

| Baseline | Tag | Milestone | Critérios de estabelecimento |
|---|---|---|---|
| **B0 — Estrutural** | `v0.1.0` | M1 — Fundação | Estrutura em camadas criada; *walking skeleton* (`GET /health`) implantável; pipeline verde de ponta a ponta |
| **B1 — Funcional** | `v0.2.0` | M2 — Desenvolvimento | Todas as regras de negócio implementadas; nenhum endpoint responde 501; cobertura real ≥ 70% |
| **B2 — Entrega** | `v1.0.0` | M4 — Entrega | Aceitação BDD e não funcional passando contra o container; deploy no Render validado por smoke test; auditoria aprovada; documentação final |

Correções após uma baseline geram versões **PATCH** (`v1.0.1`); novas funcionalidades
compatíveis geram **MINOR**. Uma baseline publicada **nunca** é alterada: a tag não é
movida nem apagada.

# 6. Controle de mudanças

## 6.1 Fluxo padrão (toda mudança)

```
 Issue  -->  Branch  -->  Commits  -->  Pull Request  -->  Revisão (1 aprovação)
 (To Do)    (In Progress)             (Review)              + CI verde (commit-stage)
                                                                    |
            Done  <--  Implantação automática  <--  Squash merge na main
```

1. Toda mudança nasce de uma **issue** com contexto, tarefas e critérios de aceite.
2. O responsável cria a branch a partir da `main` atualizada e move a issue para **In Progress**.
3. Os commits seguem Conventional Commits (validados pelo hook `commit-msg`).
4. O **PR** referencia a issue (`Closes #N`), preenche o template e move a issue para **Review**.
5. O PR só é integrado com **1 aprovação** de outro membro (o CODEOWNERS sugere o revisor)
   e com o job **`commit-stage` verde**.
6. A integração é feita por **squash merge**; a branch é apagada automaticamente.
7. O push na `main` dispara o pipeline completo, que implanta a nova versão.

## 6.2 Quando é necessária uma Solicitação de Mudança (SM)

Depois que um IC entra em uma baseline, alterações que mudam **escopo, requisitos,
arquitetura, pipeline, políticas de GC ou prazos** exigem uma SM aberta com o template
**"Solicitação de Mudança"** (`.github/ISSUE_TEMPLATE/change-request.yml`). Correções
de bugs e tarefas já planejadas em issues **não** precisam de SM.

## 6.3 Avaliação pelo CCB

1. O solicitante preenche descrição, justificativa, ICs afetados, análise de impacto e prioridade.
2. O CCB (M1 + dono da área) avalia em até 1 dia útil e registra a decisão no campo
   *Decisão do CCB* e em um comentário: **Aprovada**, **Rejeitada** ou **Adiada**.
3. SMs aprovadas viram issues normais (ou são a própria issue) e seguem o fluxo da seção 6.1.
4. SMs rejeitadas são fechadas com a justificativa.

# 7. Política de branches e integração

O projeto adota o **GitHub Flow**:

* `main` é a única branch de longa duração e deve estar **sempre implantável**.
* Branches de trabalho são curtas (idealmente < 2 dias) e nomeadas por tipo:

| Prefixo | Uso |
|---|---|
| `feature/` | nova funcionalidade |
| `fix/` | correção de bug |
| `docs/` | documentação |
| `test/` | testes |
| `ci/` | pipeline, Docker, scripts |
| `chore/` | manutenção e releases |

**Regras de integração:** PR obrigatório, 1 aprovação, CI verde e branch atualizada
com a `main`; merge somente por *squash*; branch apagada após o merge.

**Decisão sobre proteção da branch `main`:** por decisão da equipe, as regras acima
**não** são impostas tecnicamente por *branch protection* do GitHub; elas são garantidas
por processo (template de PR, CODEOWNERS, revisão obrigatória combinada em equipe e
pipeline). A decisão foi registrada como Solicitação de Mudança (issue #32, aprovada pelo CCB). O risco
aceito é um push direto na `main`; ele é mitigado pelos hooks de pre-commit e pelo
pipeline, que impede a implantação de código que não passe nos testes.

# 8. Versionamento e releases

* **Esquema:** SemVer `MAJOR.MINOR.PATCH`; a fonte única da versão é
  `src/biblioteca/__init__.py` (`__version__`), lida pelo empacotamento e exposta em `GET /health`.
* **Regras de incremento** (derivadas dos tipos de commit): `fix` → PATCH; `feat` → MINOR;
  `feat!` / `BREAKING CHANGE` → MAJOR. Durante o desenvolvimento a série é `0.y.z`.
* **CHANGELOG:** formato *Keep a Changelog*; todo PR relevante adiciona uma linha em
  `[Unreleased]`, nas seções Adicionado / Alterado / Corrigido / Removido.
* **Processo de release** (responsável: M1):
  1. `python scripts/release.py preparar X.Y.Z` atualiza a versão e move `[Unreleased]`
     para `[X.Y.Z] - data` no CHANGELOG, em uma branch `chore/release-vX.Y.Z`;
  2. PR `chore(release): vX.Y.Z` revisado e integrado;
  3. `python scripts/release.py tag X.Y.Z` cria a tag anotada na `main` e a envia;
  4. o pipeline publica a imagem `:vX.Y.Z`, implanta e cria a GitHub Release; o workflow
     `entregaveis` anexa o PDF do plano e o zip do repositório.

# 9. Pipeline de implantação

Arquivo `.circleci/config.yml` (CircleCI), disparado a cada push na `main` (e em tags
`vX.Y.Z`). Nas demais branches roda apenas a etapa de commit. A decisão de usar o
CircleCI está registrada no ADR 0003.

```
 push main
    |
    v
 +--------------------+     +------------------------+     +-------------------------+
 | 1. COMMIT          |     | 2. TESTE DE ACEITACAO  |     | 3. LANCAMENTO           |
 | ruff + mypy        | --> | docker build (1 vez)   | --> | push da MESMA imagem    |
 | python -m build    |     | sobe container         |     |   no GHCR (sha/latest/  |
 | testes unidade +   |     | aguarda healthcheck    |     |   vX.Y.Z)               |
 |   integracao       |     | pytest -m acceptance:  |     | scripts/deploy.sh       |
 | cobertura >= 70%   |     |  - BDD (Gherkin pt)    |     |   (Render deploy hook)  |
 | artefatos: wheel,  |     |  - p95 < 500 ms        |     | scripts/smoke_test.sh   |
 |   cobertura, JUnit |     | imagem aprovada vira   |     |   (confere o commit)    |
 +--------------------+     |   artefato             |     | GitHub Release (tags)   |
                            +------------------------+     +-------------------------+
```

**Critérios de bloqueio:** qualquer falha de lint, tipagem, build, teste ou cobertura
abaixo de 70% interrompe o pipeline na etapa de commit; uma falha em cenário de
aceitação impede o lançamento. O princípio *build once, deploy many* garante que a
imagem implantada é exatamente a que foi testada: ela passa da etapa de aceitação
para a de lançamento pelo *workspace* do CircleCI. Se for preciso exigir aprovação
manual, basta incluir um job `type: approval` antes do lançamento.

**Requisito não funcional:** p95 da latência < 500 ms em `GET /health`, `GET /livros`
e `POST /emprestimos` (50 requisições), verificado na etapa de aceitação; critério e
resultados em `docs/desempenho.md`.

**Simulação de atraso nos testes de aceitação:** o container de teste sobe com
`PERMITIR_DATA_SIMULADA=true`, que habilita o cabeçalho `X-Data-Simulada`. A imagem é
a mesma de produção; só a configuração do ambiente muda, e em produção o cabeçalho é
recusado com 403.

**Segredos:** nenhum segredo é versionado. O deploy hook do Render é o secret
`RENDER_DEPLOY_HOOK_URL`; a URL pública é a variável `RENDER_APP_URL`; a publicação
no GHCR usa um Personal Access Token (`GHCR_USER`/`GHCR_TOKEN`). Todos ficam em
*Project Settings → Environment Variables* do CircleCI, mascarados nos logs.

# 10. Contabilização da situação (status accounting)

| Informação | Onde é registrada | Quem atualiza |
|---|---|---|
| Estado de cada tarefa | GitHub Project (Kanban) | Responsável pela issue |
| Progresso por etapa | Milestones M1–M4 (% de issues fechadas) | Automático |
| Histórico de mudanças por IC | `git log` / histórico de PRs | Automático |
| Resultado de build, testes e cobertura | Execuções do CircleCI (abas Tests e Artifacts) | Automático |
| Versões publicadas | CHANGELOG, GitHub Releases, tags do GHCR | M1 / pipeline |
| Versão em produção | `GET /health` (campos `version` e `commit`) | Pipeline |
| Decisões de arquitetura | `docs/adr/` | Autor da decisão |
| Solicitações de mudança | Issues com label `gc` e prefixo `[SM]` | Solicitante / CCB |

O Gerente de Configuração revisa o quadro diariamente durante a semana de
desenvolvimento e sinaliza no grupo as issues bloqueadas por dependência.

# 11. Auditorias de configuração

Duas auditorias são realizadas antes da baseline B2 (`v1.0.0`), conduzidas pelo M1 com
o apoio de um membro de QA:

* **Auditoria funcional (FCA):** verifica se o produto atende aos requisitos — todos os
  critérios de aceite das issues fechadas, cenários BDD e teste não funcional passando,
  requisitos mínimos do trabalho atendidos (≥ 10 classes/arquivos e ≥ 20 métodos).
* **Auditoria física (PCA):** verifica se os ICs listados na seção 4 existem na tag,
  se o CHANGELOG e a versão estão consistentes, se não há segredos ou arquivos indevidos
  versionados e se os artefatos (imagem, PDF, zip) correspondem ao commit da tag.

O checklist e o resultado ficam em `docs/plano-gc/auditoria.md`.

# 12. Cronograma

| Milestone | Data-limite | Entregas | Issues |
|---|---|---|---|
| M1 - Fundação e Plano de GC | 01/12/2026 | Plano de GC, políticas, entidades, infraestrutura, fixtures, cenários BDD, Docker | #6, #7, #11, #15, #19, #23, #27 |
| M2 - Desenvolvimento e Testes | 03/12/2026 | Serviços, repositórios, API, testes de unidade e integração; baseline B1 (`v0.2.0`) | #12–#14, #16–#18, #20, #21 |
| M3 - Pipeline e Implantação | 05/12/2026 | Aceitação contra o container, gate de cobertura, deploy no Render | #22, #24, #25, #28–#30 |
| M4 - Entrega e Apresentação | 06/12/2026 | Baseline B2 (`v1.0.0`), auditoria, PDF do plano, zip, slides | #8, #9, #10, #26 |

# 13. Treinamento e recursos

**Recursos.** Todas as ferramentas usadas são gratuitas para repositórios públicos:
GitHub (repositório, issues, GHCR), CircleCI (plano *Free*), Render (plano *Free*) e
Docker. Cada membro precisa apenas de Git, Python 3.12 e, opcionalmente, Docker.

**Treinamento.** O conhecimento necessário está documentado no próprio repositório, e
cada membro o lê antes da primeira contribuição:

| Assunto | Material |
|---|---|
| Montar o ambiente e rodar as suítes | `README.md` (seção "Como rodar") e `Makefile` |
| Fluxo de branches, commits e revisão | `CONTRIBUTING.md` |
| Regras de negócio e rotas da API | `docs/casos-de-uso.md` |
| Decisões de arquitetura e de pipeline | `docs/adr/` |
| Configurar o CircleCI e o Render | `README.md` (seção "Pipeline de implantação") |

Os hooks de pre-commit (ruff, mypy e validação de Conventional Commits) funcionam como
treinamento contínuo: apontam o desvio no momento em que ele acontece.

# 14. Controle de software de terceiros

O projeto não tem subcontratantes. O software de terceiros é controlado assim:

* **Bibliotecas Python:** declaradas em `pyproject.toml` com versão mínima; qualquer
  inclusão ou atualização passa por PR e pelo pipeline completo.
* **Imagem base Docker:** `python:3.12-slim`, fixada no `Dockerfile` (IC de infraestrutura).
* **Atualizações:** o Dependabot abre PRs semanais para dependências Python e Docker;
  só são integradas com o pipeline verde.
* **Serviços externos** (CircleCI, GHCR, Render): a configuração de cada um é versionada
  (`.circleci/config.yml`, `Dockerfile`, `scripts/deploy.sh`); os segredos ficam fora do
  repositório. A lógica de implantação está em scripts, o que permite trocar de fornecedor
  sem reescrever o pipeline (ver ADR 0003).
