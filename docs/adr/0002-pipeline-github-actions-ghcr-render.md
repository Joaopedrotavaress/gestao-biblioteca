# ADR 0002 — Pipeline no GitHub Actions com imagem no GHCR e deploy no Render

> **Atualização (06/12/2026):** a ferramenta de CI/CD passou a ser o CircleCI — ver [ADR 0003](0003-migracao-do-pipeline-para-circleci.md). GHCR e Render continuam valendo.

- **Status:** aceito
- **Data:** 2026-11-30

## Contexto

O pipeline deve ter etapas de commit, teste de aceitação e lançamento, disparadas a
cada push na `main`, com entrega em servidor gratuito ou container Docker.

## Decisão

* GitHub Actions com três jobs encadeados: `commit-stage` → `acceptance-stage` → `release-stage`.
* A imagem Docker é construída **uma única vez** na etapa de aceitação, testada e repassada
  como artefato à etapa de lançamento (*build once, deploy many*).
* Publicação no GHCR (gratuito para repositório público, autenticação via `GITHUB_TOKEN`).
* Deploy no Render (plano free, serviço baseado em imagem) acionado por *deploy hook*
  com o parâmetro `imgURL` apontando para a tag `sha-<commit>`.
* `docker compose up` como alternativa de implantação local.

## Consequências

* ✅ O artefato implantado é exatamente o que passou nos testes de aceitação.
* ✅ Rastreabilidade: `GET /health` informa o commit em execução; o smoke test o verifica.
* ⚠️ Plano free do Render hiberna e usa disco efêmero (SQLite reiniciado a cada deploy).
* ⚠️ O pacote no GHCR precisa ser tornado público uma vez, manualmente.
