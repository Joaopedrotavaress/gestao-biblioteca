"""Testes de unidade do script de release (scripts/release.py)."""

import pytest

from scripts.release import (
    ReleaseError,
    atualizar_changelog,
    atualizar_versao,
    itens_unreleased,
    ler_versao_atual,
    versao_para_tupla,
)

CHANGELOG = """# Changelog

## [Unreleased]

### Adicionado

- Serviço de empréstimos.

## [0.1.0] - 2026-11-30

### Adicionado

- Estrutura inicial.

[Unreleased]: https://github.com/gustavoprehl/gestao-biblioteca/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/gustavoprehl/gestao-biblioteca/releases/tag/v0.1.0
"""


@pytest.mark.parametrize(("versao", "esperado"), [("0.1.0", (0, 1, 0)), ("1.10.2", (1, 10, 2))])
def test_versao_para_tupla_valida(versao: str, esperado: tuple[int, int, int]) -> None:
    assert versao_para_tupla(versao) == esperado


@pytest.mark.parametrize("versao", ["1.0", "v1.0.0", "01.0.0", "1.0.0-rc1", ""])
def test_versao_para_tupla_rejeita_formato_invalido(versao: str) -> None:
    with pytest.raises(ReleaseError):
        versao_para_tupla(versao)


def test_le_e_atualiza_versao() -> None:
    conteudo = '"""Doc."""\n\n__version__ = "0.1.0"\n'

    assert ler_versao_atual(conteudo) == "0.1.0"
    assert ler_versao_atual(atualizar_versao(conteudo, "0.2.0")) == "0.2.0"


def test_itens_unreleased() -> None:
    assert itens_unreleased(CHANGELOG) == "### Adicionado\n\n- Serviço de empréstimos."


def test_atualizar_changelog_move_itens_e_atualiza_links() -> None:
    novo = atualizar_changelog(CHANGELOG, "0.1.0", "0.2.0", "2026-12-03")

    assert "## [Unreleased]\n\n## [0.2.0] - 2026-12-03\n\n### Adicionado" in novo
    assert itens_unreleased(novo) == ""
    assert (
        "[Unreleased]: https://github.com/gustavoprehl/gestao-biblioteca/compare/v0.2.0...HEAD"
        in novo
    )
    assert (
        "[0.2.0]: https://github.com/gustavoprehl/gestao-biblioteca/compare/v0.1.0...v0.2.0" in novo
    )


def test_atualizar_changelog_falha_sem_itens() -> None:
    vazio = atualizar_changelog(CHANGELOG, "0.1.0", "0.2.0", "2026-12-03")

    with pytest.raises(ReleaseError, match="vazio"):
        atualizar_changelog(vazio, "0.2.0", "0.3.0", "2026-12-04")


def test_atualizar_changelog_falha_com_versao_repetida() -> None:
    with pytest.raises(ReleaseError, match="já existe"):
        atualizar_changelog(CHANGELOG, "0.0.9", "0.1.0", "2026-12-03")
