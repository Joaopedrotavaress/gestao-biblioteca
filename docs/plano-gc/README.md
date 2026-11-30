---
title: "Plano de Gerenciamento de Configuração — Gestão de Biblioteca"
subtitle: "Gerência de Configuração e Evolução de Software — PUC Minas"
date: "2026"
lang: pt-BR
---

<!--
  Este plano é um ITEM DE CONFIGURAÇÃO: alterações seguem o fluxo de PR e,
  após a baseline, exigem Solicitação de Mudança.
  Gerar PDF:  pandoc docs/plano-gc/README.md -o docs/plano-gc/plano-gc.pdf --toc -V geometry:margin=2.5cm
  TODO(#6): redigir todas as seções abaixo.
-->

# 1. Introdução

## 1.1 Propósito
<!-- TODO(#6) -->

## 1.2 Escopo
<!-- TODO(#6): sistema, entregáveis e o que está fora do escopo. -->

## 1.3 Definições e siglas
| Sigla | Significado |
|---|---|
| GC | Gerência de Configuração |
| IC | Item de Configuração |
| CCB | Comitê de Controle de Configuração (*Change Control Board*) |
| SM | Solicitação de Mudança |
| CI/CD | Integração/Entrega Contínua |

# 2. Papéis e responsabilidades
<!-- TODO(#6): tabela membro × papel × responsabilidades × ICs sob sua guarda (ver README e CODEOWNERS). -->

# 3. Ferramentas e ambiente
<!-- TODO(#6): Git/GitHub, GitHub Projects, GitHub Actions, GHCR, Render, Docker, pytest, ruff, mypy, pre-commit, pandoc. -->

# 4. Identificação dos itens de configuração
<!-- TODO(#6): lista de ICs (código, testes, pipeline, Dockerfile, pyproject, docs, plano de GC),
     convenção de nomes, localização no repositório e responsável. -->

# 5. Baselines
<!-- TODO(#6): baselines planejadas (ex.: B0 estrutura = v0.1.0; B1 funcional; B2 entrega = v1.0.0),
     critérios de estabelecimento e como são marcadas (tags git). -->

# 6. Controle de mudanças
<!-- TODO(#6): fluxo Issue → branch → PR → revisão → CI → merge; quando é necessária uma SM;
     composição e funcionamento do CCB; template change-request.yml. -->

# 7. Política de branches e integração
<!-- TODO(#6)/(#7): GitHub Flow, nomes de branch, proteção da main, regra de PR. -->

# 8. Versionamento e releases
<!-- TODO(#6)/(#8): SemVer, tags vX.Y.Z, CHANGELOG (Keep a Changelog), GitHub Releases, imagens no GHCR. -->

# 9. Pipeline de implantação
<!-- TODO(#6): etapas de commit, aceitação e lançamento; diagrama; critérios de bloqueio. -->

# 10. Contabilização da situação (status accounting)
<!-- TODO(#6): GitHub Project (Kanban), milestones, relatórios do pipeline, CHANGELOG. -->

# 11. Auditorias de configuração
<!-- TODO(#6)/(#9): auditoria funcional e física antes da v1.0.0 (checklist e resultado). -->

# 12. Cronograma
| Milestone | Data | Entregas |
|---|---|---|
| M1 - Fundação e Plano de GC | 01/12/2026 | Estrutura, políticas, plano (rascunho) |
| M2 - Desenvolvimento e Testes | 03/12/2026 | Domínio, serviços, API, testes |
| M3 - Pipeline e Implantação | 05/12/2026 | Pipeline completo, deploy no Render |
| M4 - Entrega e Apresentação | 06/12/2026 | v1.0.0, PDF do plano, zip, slides |
