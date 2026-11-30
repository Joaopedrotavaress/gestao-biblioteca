"""Formato padrão de erro da API."""

from pydantic import BaseModel


class ErroResponse(BaseModel):
    """Corpo das respostas 4xx/5xx de negócio.

    TODO(#18): usar nos handlers globais e declarar em ``responses=`` das rotas.
    """

    codigo: str
    mensagem: str
