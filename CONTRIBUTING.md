# Guia de Contribuição

Este documento resume as regras de Gerência de Configuração do projeto. A versão
completa e justificada está no [Plano de GC](docs/plano-gc/).

## 1. Preparando o ambiente

```bash
git clone https://github.com/gustavoprehl/gestao-biblioteca.git
cd gestao-biblioteca
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pre-commit install --hook-type pre-commit --hook-type commit-msg
```

Rodar: `uvicorn biblioteca.main:create_app --factory --reload` → <http://localhost:8000/docs>
Testar: `pytest -m unit`, `pytest -m integration`, `pytest -m acceptance`
Ou via Docker: `docker compose up --build`

## 2. Fluxo de trabalho (GitHub Flow)

```
main (sempre implantável)
 ├── feature/<issue>-descricao-curta   ex.: feature/12-servico-emprestimo
 ├── fix/<issue>-descricao-curta       ex.: fix/40-multa-arredondamento
 ├── docs/<issue>-descricao-curta      ex.: docs/6-plano-gc
 ├── test/<issue>-descricao-curta      ex.: test/20-testes-servicos
 ├── ci/<issue>-descricao-curta        ex.: ci/28-etapa-commit
 └── chore/<issue>-descricao-curta     ex.: chore/release-v1.0.0
```

1. Pegue uma issue do Project (mova para **In Progress**) e atribua a você.
2. Crie a branch a partir da `main` atualizada: `git switch main && git pull && git switch -c feature/7-servico-emprestimo`.
3. Faça commits pequenos seguindo **Conventional Commits**.
4. Abra o PR para a `main` cedo (pode ser *draft*), com `Closes #<issue>` na descrição. Mova a issue para **Review**.
   Se a issue **depende** de outra ainda aberta, declare isso na seção *Dependências* do template.
   Nesse caso use `Refs #<issue>` (em vez de `Closes`) se a issue não ficar totalmente concluída.
5. Para fazer merge, o PR precisa de:
   - ✅ **1 aprovação** de outro membro (CODEOWNERS sugere o revisor);
   - ✅ **CI verde** (job `commit-stage`);
   - ✅ branch atualizada com a `main`.
6. O merge é sempre **Squash and merge** (as outras opções estão desabilitadas). O título do
   commit final é o título do PR, então o título do PR **deve** seguir Conventional Commits.
7. A branch é apagada automaticamente após o merge.

> **Atenção:** por decisão registrada na [SM #32](https://github.com/gustavoprehl/gestao-biblioteca/issues/32),
> a `main` **não** tem *branch protection* técnica. As regras acima valem por acordo da equipe:
> **nunca** faça push direto nem force push na `main`, e não faça merge do seu próprio PR
> sem a aprovação de outro membro. O pipeline continua bloqueando a implantação de código quebrado.

### Revisando um PR

* Confira se os critérios de aceite da issue foram atendidos e se há testes.
* Rode localmente quando fizer sentido (`git fetch && git switch <branch>`).
* Use **Approve** apenas quando o PR puder ir para a `main` como está; caso contrário, **Request changes**.
* Prazo de revisão combinado: **até 12 h** depois do pedido (a entrega é em 06/12).

## 3. Conventional Commits

```
<tipo>(<escopo opcional>): <descrição no imperativo, minúscula>

[corpo opcional]

[rodapé opcional: Closes #12 / BREAKING CHANGE: ...]
```

| Tipo | Uso | Efeito na versão |
|---|---|---|
| `feat` | nova funcionalidade | MINOR |
| `fix` | correção de bug | PATCH |
| `docs` | documentação | — |
| `test` | testes | — |
| `refactor` | refatoração sem mudar comportamento | — |
| `ci` / `build` | pipeline, Docker, empacotamento | — |
| `chore` | tarefas gerais | — |
| `feat!` ou `BREAKING CHANGE:` | quebra de compatibilidade | MAJOR |

Exemplos: `feat(emprestimo): impedir empréstimo com multa pendente`,
`test(multa): cobrir teto da multa máxima`, `ci: publicar imagem no GHCR`.

O hook `commit-msg` do pre-commit valida o formato.

## 4. Versionamento (SemVer) e releases

* Versão em `src/biblioteca/__init__.py` (`__version__`), formato `MAJOR.MINOR.PATCH`.
* `0.x.y` durante o desenvolvimento; `v1.0.0` é a entrega final.
* Para lançar uma versão (responsável: Gerente de Configuração):
  1. PR `chore(release): vX.Y.Z` atualizando `__version__` e movendo os itens de
     `[Unreleased]` do [CHANGELOG](CHANGELOG.md) para `[X.Y.Z] - AAAA-MM-DD`;
  2. após o merge: `git tag -a vX.Y.Z -m "vX.Y.Z" && git push origin vX.Y.Z`;
  3. o pipeline publica a imagem `:vX.Y.Z` e cria a GitHub Release.

## 5. Solicitações de mudança

Mudanças em itens de configuração já baselinados (requisitos, arquitetura,
pipeline, plano de GC) exigem uma issue **Solicitação de Mudança** (template
`change-request`) aprovada pelo CCB (Gerente de Configuração + 1 membro da área
afetada) antes de abrir o PR.

## 6. Padrões de código

* `ruff check . && ruff format .` (o pre-commit roda automaticamente).
* `mypy` em modo `strict` para `src/`.
* Toda regra de negócio nova precisa de teste de unidade; todo endpoint novo, de teste de integração.
* Cobertura mínima: **70%** (o pipeline falha abaixo disso).
* Referencie a issue nos `TODO`: `# TODO(#12): ...`.
