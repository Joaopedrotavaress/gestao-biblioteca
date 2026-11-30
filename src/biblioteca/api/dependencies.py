"""Injeção de dependências da API (composition root dos serviços).

As rotas recebem serviços prontos via ``Depends``; os serviços recebem
repositórios concretos aqui. Nos testes, use ``app.dependency_overrides``
para trocar qualquer provedor.
"""

from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy import Engine
from sqlalchemy.orm import Session

from biblioteca.config import Settings
from biblioteca.infra.database import session_scope
from biblioteca.services.emprestimo_service import EmprestimoService
from biblioteca.services.livro_service import LivroService
from biblioteca.services.multa_service import MultaService
from biblioteca.services.reserva_service import ReservaService
from biblioteca.services.usuario_service import UsuarioService


def get_app_settings(request: Request) -> Settings:
    """Settings da aplicação corrente."""
    settings: Settings = request.app.state.settings
    return settings


def get_engine(request: Request) -> Engine:
    """Engine do banco da aplicação corrente."""
    engine: Engine = request.app.state.engine
    return engine


def get_session(request: Request) -> Iterator[Session]:
    """Sessão por requisição (commit ao final, rollback em erro)."""
    yield from session_scope(request.app.state.session_factory)


SettingsDep = Annotated[Settings, Depends(get_app_settings)]
EngineDep = Annotated[Engine, Depends(get_engine)]
SessionDep = Annotated[Session, Depends(get_session)]


def get_livro_service(session: SessionDep) -> LivroService:
    """Monta ``LivroService`` com repositórios SQLAlchemy."""
    # TODO(#17)
    raise NotImplementedError


def get_usuario_service(session: SessionDep) -> UsuarioService:
    """Monta ``UsuarioService``."""
    # TODO(#17)
    raise NotImplementedError


def get_multa_service(session: SessionDep, settings: SettingsDep) -> MultaService:
    """Monta ``MultaService`` com a política derivada de ``Settings``."""
    # TODO(#17)
    raise NotImplementedError


def get_reserva_service(session: SessionDep) -> ReservaService:
    """Monta ``ReservaService``."""
    # TODO(#17)
    raise NotImplementedError


def get_emprestimo_service(
    session: SessionDep,
    settings: SettingsDep,
    multas: Annotated[MultaService, Depends(get_multa_service)],
    reservas: Annotated[ReservaService, Depends(get_reserva_service)],
) -> EmprestimoService:
    """Monta ``EmprestimoService`` com seus colaboradores."""
    # TODO(#17)
    raise NotImplementedError


LivroServiceDep = Annotated[LivroService, Depends(get_livro_service)]
UsuarioServiceDep = Annotated[UsuarioService, Depends(get_usuario_service)]
MultaServiceDep = Annotated[MultaService, Depends(get_multa_service)]
ReservaServiceDep = Annotated[ReservaService, Depends(get_reserva_service)]
EmprestimoServiceDep = Annotated[EmprestimoService, Depends(get_emprestimo_service)]
