"""Tratamento global de erros: converte exceções em respostas ``ErroResponse``."""

import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

from biblioteca.api.schemas.erro import ErroResponse
from biblioteca.domain.exceptions import (
    DomainError,
    RecursoNaoEncontradoError,
    RegraDeNegocioError,
    ValidacaoError,
)

logger = logging.getLogger("biblioteca.api")

#: Respostas de erro de negócio declaradas no OpenAPI das rotas.
RESPOSTAS_DE_ERRO: dict[int | str, dict[str, object]] = {
    404: {"model": ErroResponse, "description": "Recurso não encontrado"},
    409: {"model": ErroResponse, "description": "Violação de regra de negócio"},
}


class RelogioSimuladoDesabilitadoError(Exception):
    """O cabeçalho ``X-Data-Simulada`` foi enviado a um ambiente que não o aceita."""


def status_http(exc: DomainError) -> int:
    """Status HTTP correspondente à família da exceção de domínio."""
    if isinstance(exc, RecursoNaoEncontradoError):
        return 404
    if isinstance(exc, ValidacaoError):
        return 422
    if isinstance(exc, RegraDeNegocioError):
        return 409
    return 400


def _resposta(status: int, codigo: str, mensagem: str) -> JSONResponse:
    corpo = ErroResponse(codigo=codigo, mensagem=mensagem)
    return JSONResponse(status_code=status, content=corpo.model_dump())


async def _erro_de_dominio(request: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, DomainError)
    status = status_http(exc)
    logger.info(
        "erro de negócio",
        extra={"codigo": exc.codigo, "status": status, "path": request.url.path},
    )
    return _resposta(status, exc.codigo, exc.mensagem)


async def _erro_de_integridade(request: Request, exc: Exception) -> JSONResponse:
    logger.warning("violação de integridade no banco", extra={"path": request.url.path})
    return _resposta(409, "conflito", "A operação conflita com o estado atual dos dados")


async def _relogio_desabilitado(request: Request, exc: Exception) -> JSONResponse:
    return _resposta(
        403, "data_simulada_desabilitada", "Este ambiente não aceita o cabeçalho X-Data-Simulada"
    )


async def _nao_implementado(request: Request, exc: Exception) -> JSONResponse:
    """Converte ``NotImplementedError`` em HTTP 501 (funcionalidade ainda não disponível)."""
    return JSONResponse(
        status_code=501,
        content={"detail": "Funcionalidade ainda não implementada", "path": request.url.path},
    )


def registrar_handlers(app: FastAPI) -> None:
    """Registra os handlers globais de exceção na aplicação."""
    app.add_exception_handler(DomainError, _erro_de_dominio)
    app.add_exception_handler(IntegrityError, _erro_de_integridade)
    app.add_exception_handler(RelogioSimuladoDesabilitadoError, _relogio_desabilitado)
    app.add_exception_handler(NotImplementedError, _nao_implementado)
