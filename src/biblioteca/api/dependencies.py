"""Injeção de dependências da API (composition root dos serviços).

As rotas recebem serviços prontos via ``Depends``; os serviços recebem
repositórios concretos aqui. Nos testes, use ``app.dependency_overrides``
para trocar qualquer provedor.
"""

from collections.abc import Iterator
from datetime import date
from typing import Annotated

from fastapi import Depends, Header, Request
from sqlalchemy import Engine
from sqlalchemy.orm import Session

from biblioteca.api.errors import RelogioSimuladoDesabilitadoError
from biblioteca.config import Settings
from biblioteca.domain.politicas import PoliticaBiblioteca, Relogio
from biblioteca.infra.database import session_scope
from biblioteca.repositories.sqlalchemy.emprestimo_repository import (
    SqlAlchemyEmprestimoRepository,
)
from biblioteca.repositories.sqlalchemy.livro_repository import (
    SqlAlchemyAutorRepository,
    SqlAlchemyLivroRepository,
)
from biblioteca.repositories.sqlalchemy.multa_repository import SqlAlchemyMultaRepository
from biblioteca.repositories.sqlalchemy.reserva_repository import SqlAlchemyReservaRepository
from biblioteca.repositories.sqlalchemy.usuario_repository import SqlAlchemyUsuarioRepository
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


def get_politica(settings: SettingsDep) -> PoliticaBiblioteca:
    """Política de empréstimo e multa derivada de ``Settings``."""
    return PoliticaBiblioteca(
        prazo_emprestimo_dias=settings.prazo_emprestimo_dias,
        limite_emprestimos_por_usuario=settings.limite_emprestimos_por_usuario,
        multa_diaria=settings.multa_diaria,
        multa_maxima=settings.multa_maxima,
        max_renovacoes=settings.max_renovacoes,
    )


def get_relogio(
    settings: SettingsDep,
    x_data_simulada: Annotated[
        date | None,
        Header(
            description=(
                "Somente em ambientes de teste (`PERMITIR_DATA_SIMULADA=true`): data, no "
                "formato AAAA-MM-DD, que a requisição deve considerar como 'hoje'."
            )
        ),
    ] = None,
) -> Relogio:
    """Relógio da requisição: a data real ou, em ambiente de teste, a data simulada."""
    if x_data_simulada is None:
        return date.today
    if not settings.permitir_data_simulada:
        raise RelogioSimuladoDesabilitadoError
    data_simulada = x_data_simulada
    return lambda: data_simulada


PoliticaDep = Annotated[PoliticaBiblioteca, Depends(get_politica)]
RelogioDep = Annotated[Relogio, Depends(get_relogio)]


def get_livro_service(session: SessionDep, relogio: RelogioDep) -> LivroService:
    """Monta ``LivroService`` com repositórios SQLAlchemy."""
    return LivroService(
        SqlAlchemyLivroRepository(session), SqlAlchemyAutorRepository(session), relogio
    )


def get_usuario_service(session: SessionDep) -> UsuarioService:
    """Monta ``UsuarioService``."""
    return UsuarioService(
        SqlAlchemyUsuarioRepository(session), SqlAlchemyEmprestimoRepository(session)
    )


def get_multa_service(
    session: SessionDep, politica: PoliticaDep, relogio: RelogioDep
) -> MultaService:
    """Monta ``MultaService`` com a política derivada de ``Settings``."""
    return MultaService(SqlAlchemyMultaRepository(session), politica, relogio)


def get_reserva_service(session: SessionDep, relogio: RelogioDep) -> ReservaService:
    """Monta ``ReservaService``."""
    return ReservaService(
        SqlAlchemyReservaRepository(session),
        SqlAlchemyLivroRepository(session),
        SqlAlchemyUsuarioRepository(session),
        relogio,
    )


def get_emprestimo_service(
    session: SessionDep,
    politica: PoliticaDep,
    relogio: RelogioDep,
    multas: Annotated[MultaService, Depends(get_multa_service)],
    reservas: Annotated[ReservaService, Depends(get_reserva_service)],
) -> EmprestimoService:
    """Monta ``EmprestimoService`` com seus colaboradores."""
    return EmprestimoService(
        livros=SqlAlchemyLivroRepository(session),
        usuarios=SqlAlchemyUsuarioRepository(session),
        emprestimos=SqlAlchemyEmprestimoRepository(session),
        multas=multas,
        reservas=reservas,
        politica=politica,
        relogio=relogio,
    )


LivroServiceDep = Annotated[LivroService, Depends(get_livro_service)]
UsuarioServiceDep = Annotated[UsuarioService, Depends(get_usuario_service)]
MultaServiceDep = Annotated[MultaService, Depends(get_multa_service)]
ReservaServiceDep = Annotated[ReservaService, Depends(get_reserva_service)]
EmprestimoServiceDep = Annotated[EmprestimoService, Depends(get_emprestimo_service)]
