## Descrição

<!-- O que muda e por quê. -->

Closes #
<!-- Use "Refs #N" se o PR não conclui a issue por completo. -->

## Dependências

<!-- Issues/PRs que precisam entrar antes deste, ou que bloqueiam parte dos critérios de aceite.
     Ex.: "depende de #11 (entidades)". Escreva "Nenhuma" se não houver. -->

## Tipo de mudança

- [ ] `feat` — nova funcionalidade
- [ ] `fix` — correção de bug
- [ ] `test` — testes
- [ ] `docs` — documentação
- [ ] `ci` / `build` — pipeline, Docker, empacotamento
- [ ] `refactor` / `chore`
- [ ] **Breaking change** (exige Solicitação de Mudança aprovada: #___)

## Checklist

- [ ] Título do PR segue Conventional Commits (`tipo(escopo): descrição`)
- [ ] Branch nomeada `feature|fix|docs|test|ci/<issue>-descricao`
- [ ] Testes adicionados/atualizados (unidade para regra de negócio, integração para endpoint)
- [ ] `ruff check .`, `ruff format --check .`, `mypy` e `pytest` passam localmente
- [ ] Cobertura continua ≥ 70%
- [ ] `CHANGELOG.md` atualizado em `[Unreleased]` (se aplicável)
- [ ] Documentação atualizada (README / Plano de GC / ADR), se aplicável

## Como testar

<!-- Passos ou comandos para o revisor validar. -->

## Evidências

<!-- Prints, saída de testes, link do run do pipeline. -->
