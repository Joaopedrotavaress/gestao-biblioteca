"""Testes de unidade do mapeamento de erros para HTTP e do logging estruturado."""

import json
import logging

import pytest

from biblioteca.api.errors import status_http
from biblioteca.domain import exceptions as exc
from biblioteca.infra.logging import JsonFormatter, configurar_logging


@pytest.mark.parametrize(
    ("erro", "status"),
    [
        (exc.RecursoNaoEncontradoError(), 404),
        (exc.ISBNInvalidoError(), 422),
        (exc.EmailInvalidoError(), 422),
        (exc.LivroIndisponivelError(), 409),
        (exc.DuplicidadeError(), 409),
        (exc.UsuarioComPendenciaError(), 409),
        (exc.DomainError(), 400),
    ],
)
def test_status_http_por_familia_de_excecao(erro: exc.DomainError, status: int) -> None:
    assert status_http(erro) == status


def test_codigos_de_erro_sao_unicos_e_estaveis() -> None:
    classes = [
        c for c in vars(exc).values() if isinstance(c, type) and issubclass(c, exc.DomainError)
    ]
    codigos = [c.codigo for c in classes]

    assert len(codigos) == len(set(codigos))
    assert exc.LivroIndisponivelError.codigo == "livro_indisponivel"


def test_mensagem_usa_o_texto_ou_a_docstring() -> None:
    assert exc.DuplicidadeError("ISBN repetido").mensagem == "ISBN repetido"
    assert exc.DuplicidadeError().mensagem.startswith("Recurso já cadastrado")


def test_json_formatter_inclui_campos_extras_e_excecao() -> None:
    try:
        raise ValueError("falhou")
    except ValueError:
        import sys

        registro = logging.LogRecord(
            "biblioteca.api", logging.ERROR, __file__, 1, "erro em %s", ("teste",), sys.exc_info()
        )
    registro.status = 500

    dados = json.loads(JsonFormatter().format(registro))

    assert dados["mensagem"] == "erro em teste"
    assert dados["nivel"] == "ERROR"
    assert dados["status"] == 500
    assert "ValueError: falhou" in dados["excecao"]


def test_configurar_logging_e_idempotente() -> None:
    configurar_logging("debug")
    configurar_logging("INFO")

    logger = logging.getLogger("biblioteca")
    assert logger.level == logging.INFO
    assert sum(isinstance(h.formatter, JsonFormatter) for h in logger.handlers) == 1
