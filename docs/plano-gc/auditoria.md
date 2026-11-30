# Auditorias de Configuração

Registro das auditorias previstas no [Plano de GC, seção 11](README.md#11-auditorias-de-configuração).
Cada baseline recebe uma auditoria **física** (PCA: os itens estão lá e são coerentes) e,
a partir da B1, uma auditoria **funcional** (FCA: o produto faz o que foi especificado).

Comandos de apoio (rodar na raiz do repositório):

```bash
TAG=v1.0.0
git ls-tree -r $TAG --name-only                     # inventário de ICs na baseline
git show $TAG:src/biblioteca/__init__.py | grep __version__
git grep -nIiE "(api[_-]?key|secret|password|token)\s*[:=]\s*['\"][^'\"]{8,}" $TAG -- .   # segredos
python scripts/contar_requisitos.py                 # requisitos mínimos (issue #10)
gh run list --branch $TAG                           # pipeline da tag
curl -s https://<app>.onrender.com/health           # versão e commit em produção
```

---

## Checklist-modelo

### Auditoria física (PCA)

| # | Verificação | Como verificar |
|---|---|---|
| F1 | Todos os ICs da seção 4.1 do plano existem na tag | `git cat-file -e <tag>:<caminho>` para cada IC |
| F2 | `__version__` == versão da tag | `git show <tag>:src/biblioteca/__init__.py` |
| F3 | CHANGELOG tem a seção `[X.Y.Z] - data` e os links de comparação | leitura do CHANGELOG na tag |
| F4 | Nenhum segredo ou arquivo indevido (`.env`, `*.db`, chaves) versionado | `git grep` acima + `git ls-tree` |
| F5 | A imagem `ghcr.io/...:vX.Y.Z` foi gerada a partir do commit da tag | label `org.opencontainers.image.revision` / run do pipeline |
| F6 | O pipeline da tag terminou com sucesso nas 3 etapas | `gh run list --branch <tag>` |
| F7 | A GitHub Release contém o PDF do plano, o zip e o `SHA256SUMS` | página da Release |
| F8 | Todos os PRs integrados desde a baseline anterior foram revisados (1 aprovação) | histórico de PRs do milestone |

### Auditoria funcional (FCA)

| # | Verificação | Como verificar |
|---|---|---|
| R1 | Todas as issues do milestone estão fechadas, com os critérios de aceite marcados | Project / milestones |
| R2 | Testes de unidade e integração passam, com cobertura ≥ 70% (real, sem exclusão de stubs) | job `commit-stage` da tag |
| R3 | Cenários BDD e teste não funcional (p95 < 500 ms) passam contra o container | job `acceptance-stage` da tag |
| R4 | Nenhum endpoint responde 501 | `GET /openapi.json` + testes de integração |
| R5 | Requisitos mínimos: ≥ 10 classes/arquivos e ≥ 20 métodos/funções | `scripts/contar_requisitos.py` |
| R6 | Produção responde com a versão da baseline | `GET /health` → `version`, `commit` |
| R7 | Solicitações de Mudança aprovadas foram implementadas; as rejeitadas, fechadas | issues `[SM]` |

---

## Auditoria B0 — `v0.1.0` (baseline estrutural)

* **Data:** 30/11/2026 · **Auditor:** @gustavoprehl (M1) · **Commit:** `b8ef7f4`
* **Escopo:** somente auditoria física (a B0 não tem requisitos funcionais além do `/health`).

| # | Resultado | Evidência / observação |
|---|---|---|
| F1 | ✔ Conforme | 27 ICs da seção 4.1 presentes; 82 arquivos versionados, 55 em `src/` e `tests/` |
| F2 | ✔ Conforme | `__version__ = "0.1.0"` |
| F3 | ✔ Conforme | `## [0.1.0] - 2026-11-30` presente |
| F4 | ✔ Conforme | busca por segredos sem ocorrências; `.env` e `*.db` estão no `.gitignore` |
| F5 | ✔ Conforme | imagem construída uma única vez na etapa de aceitação e publicada como `sha-b8ef7f4`/`v0.1.0` |
| F6 | ✔ Conforme | pipeline da tag `v0.1.0` concluído com sucesso nas 3 etapas; [Release v0.1.0](https://github.com/gustavoprehl/gestao-biblioteca/releases/tag/v0.1.0) criada |
| F7 | — N/A | workflow de entregáveis criado depois da tag (issue #9) |
| F8 | ⚠ Observação | os 2 commits da B0 foram feitos direto na `main`, antes da definição do fluxo de PR (setup inicial). A partir da B0, toda mudança passa por PR |

**Não conformidade registrada:** 40 arquivos estavam com final de linha CRLF na B0 (sem impacto
funcional). A correção (`.gitattributes` + renormalização) está no PR #34.

**Conclusão:** baseline B0 **aprovada** com 1 observação e 1 não conformidade menor tratada.

---

## Auditoria B1 — `v0.2.0` (baseline funcional)

_A preencher ao concluir o milestone M2._

## Auditoria B2 — `v1.0.0` (baseline de entrega)

_A preencher antes da entrega (06/12/2026), com o checklist completo (F1–F8 e R1–R7)._
