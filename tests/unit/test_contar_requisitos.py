"""Testes de unidade do script de requisitos mínimos (scripts/contar_requisitos.py)."""

import pytest

from scripts.contar_requisitos import (
    MARCADOR_FIM,
    MARCADOR_INICIO,
    Contagem,
    atualizar_readme,
    contar,
    contar_codigo,
)

MODULO = '''
from typing import Protocol


class Repo(Protocol):
    def obter(self, id: int) -> int: ...


class Servico:
    """Doc."""

    def implementado(self) -> int:
        return 1

    def stub(self) -> int:
        """Ainda não."""
        # TODO(#12)
        raise NotImplementedError

    def stub_com_pass(self) -> None:
        pass


def funcao_livre() -> str:
    return "ok"
'''


def test_contar_codigo_separa_stubs_e_contratos() -> None:
    classes, metodos, implementados = contar_codigo(MODULO)

    assert classes == 2
    assert metodos == 5
    assert implementados == 2  # implementado() e funcao_livre()


@pytest.mark.parametrize(
    ("contagem", "esperado"),
    [
        (Contagem(arquivos=46, classes=62, metodos=145, metodos_implementados=20), True),
        (Contagem(arquivos=46, classes=62, metodos=145, metodos_implementados=19), False),
        (Contagem(arquivos=9, classes=9, metodos=40, metodos_implementados=40), False),
        (Contagem(arquivos=3, classes=10, metodos=40, metodos_implementados=40), True),
    ],
)
def test_implementados_ok(contagem: Contagem, esperado: bool) -> None:
    assert contagem.implementados_ok is esperado


def test_atualizar_readme_substitui_entre_marcadores() -> None:
    texto = f"# T\n\n{MARCADOR_INICIO}\nvelho\n{MARCADOR_FIM}\n\nfim\n"

    novo = atualizar_readme(texto, "novo")

    assert novo == f"# T\n\n{MARCADOR_INICIO}\nnovo\n{MARCADOR_FIM}\n\nfim\n"


def test_atualizar_readme_sem_marcadores_falha() -> None:
    with pytest.raises(ValueError, match="marcadores"):
        atualizar_readme("# README sem marcadores", "x")


def test_codigo_real_atende_minimo_de_arquivos_e_classes() -> None:
    contagem = contar()

    assert contagem.arquivos >= 10
    assert contagem.classes >= 10
    assert contagem.metodos >= 20
