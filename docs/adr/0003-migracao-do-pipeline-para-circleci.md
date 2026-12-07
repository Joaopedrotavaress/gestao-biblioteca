# ADR 0003 — Migração do pipeline de implantação para o CircleCI

* **Status:** aceito (substitui parcialmente o [ADR 0002](0002-pipeline-github-actions-ghcr-render.md))
* **Data:** 2026-12-06

## Contexto

O ADR 0002 definiu o pipeline no GitHub Actions. No seminário da disciplina, porém,
cada grupo apresenta uma ferramenta de CI/CD diferente, e o tema registrado para o
nosso grupo (**G9**) é o **CircleCI**. Manter o pipeline em outra ferramenta faria o
trabalho prático e o seminário divergirem.

## Decisão

* O pipeline de implantação passa a ser o arquivo `.circleci/config.yml`, com os mesmos
  três estágios encadeados: `commit-stage` → `acceptance-stage` → `release-stage`.
* O workflow `.github/workflows/pipeline.yml` é removido, para que um push não dispare
  dois pipelines (e dois deploys).
* Permanecem como estavam: a imagem Docker única promovida entre os estágios, o registro
  no GHCR, o deploy no Render via `scripts/deploy.sh` e o `scripts/smoke_test.sh`.
* `commit-stage` usa o executor Docker (`cimg/python:3.12`); `acceptance-stage` e
  `release-stage` usam o executor `machine`, que tem Docker nativo para subir o container.
* A imagem aprovada vai da aceitação para o lançamento por *workspace* do CircleCI.
* Os testes de aceitação rodam dentro de um container `python:3.12-slim` na rede do host,
  o que dispensa instalar Python na VM e reforça o caráter de caixa-preta.
* O workflow `entregaveis.yml` (PDF do plano e zip) continua no GitHub Actions: não faz
  parte do pipeline de implantação e precisa do `GITHUB_TOKEN` para anexar à Release.

## Consequências

* ✅ Trabalho prático e seminário usam a mesma ferramenta.
* ✅ Resultados de teste (JUnit) aparecem na aba *Tests* do CircleCI; relatórios de
  cobertura ficam em *Artifacts*.
* ⚠️ O `GITHUB_TOKEN` efêmero do Actions deixa de existir: é preciso cadastrar no CircleCI
  um Personal Access Token (`GHCR_USER`/`GHCR_TOKEN`) com `write:packages` e `repo`.
* ⚠️ O projeto precisa ser conectado ao CircleCI uma vez (*Set Up Project*), e as variáveis
  de ambiente cadastradas em *Project Settings → Environment Variables*.
* ⚠️ Não há mais *environment* com aprovação manual do GitHub; se necessário, usar um job
  `type: approval` antes do `release-stage`.
