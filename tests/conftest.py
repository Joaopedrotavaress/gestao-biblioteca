"""Fixtures compartilhadas por todas as suítes.

Os testes são marcados automaticamente pelo diretório (``unit``,
``integration``, ``acceptance``), permitindo ``pytest -m unit`` etc.

Para os testes de unidade há um conjunto completo de serviços montados sobre
repositórios fake em memória (``tests/support.py``) e um relógio fixo.
"""

from collections.abc import Callable, Iterator
from datetime import date
from pathlib import Path
from types import SimpleNamespace

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from biblioteca.config import Settings
from biblioteca.domain.entities import Livro, TipoUsuario, Usuario
from biblioteca.domain.politicas import PoliticaBiblioteca
from biblioteca.main import create_app
from biblioteca.services.emprestimo_service import EmprestimoService
from biblioteca.services.livro_service import LivroService
from biblioteca.services.multa_service import MultaService
from biblioteca.services.reserva_service import ReservaService
from biblioteca.services.usuario_service import UsuarioService
from tests.support import (
    AutorRepositoryFake,
    EmprestimoRepositoryFake,
    LivroRepositoryFake,
    MultaRepositoryFake,
    RelogioFixo,
    ReservaRepositoryFake,
    UsuarioRepositoryFake,
    gerar_email,
    gerar_isbn,
)

_TESTS_DIR = Path(__file__).parent
_MARCADORES_POR_PASTA = {"unit": "unit", "integration": "integration", "acceptance": "acceptance"}

HOJE = date(2026, 3, 10)


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """Aplica o marker de acordo com a pasta do teste."""
    for item in items:
        partes = Path(item.fspath).relative_to(_TESTS_DIR).parts
        if partes and partes[0] in _MARCADORES_POR_PASTA:
            item.add_marker(getattr(pytest.mark, _MARCADORES_POR_PASTA[partes[0]]))


# ------------------------------------------------------------------ API in-process
@pytest.fixture
def settings() -> Settings:
    """Configuração de teste com SQLite em memória."""
    return Settings(
        app_env="test",
        database_url="sqlite:///:memory:",
        git_sha="test-sha",
        permitir_data_simulada=True,
    )


@pytest.fixture
def app(settings: Settings) -> FastAPI:
    """Aplicação criada pela factory com a configuração de teste."""
    return create_app(settings)


@pytest.fixture
def client(app: FastAPI) -> Iterator[TestClient]:
    """Cliente HTTP in-process."""
    with TestClient(app) as test_client:
        yield test_client


# ------------------------------------------------------------------ unidade: fakes
@pytest.fixture
def relogio() -> RelogioFixo:
    """Relógio fixo em 10/03/2026; use ``relogio.avancar(dias)``."""
    return RelogioFixo(HOJE)


@pytest.fixture
def politica() -> PoliticaBiblioteca:
    """Política padrão: 14 dias, 3 empréstimos, R$ 1,00/dia, teto R$ 50,00, 1 renovação."""
    return PoliticaBiblioteca()


@pytest.fixture
def repos() -> SimpleNamespace:
    """Repositórios fake em memória."""
    return SimpleNamespace(
        autores=AutorRepositoryFake(),
        livros=LivroRepositoryFake(),
        usuarios=UsuarioRepositoryFake(),
        emprestimos=EmprestimoRepositoryFake(),
        reservas=ReservaRepositoryFake(),
        multas=MultaRepositoryFake(),
    )


@pytest.fixture
def livro_service(repos: SimpleNamespace, relogio: RelogioFixo) -> LivroService:
    return LivroService(repos.livros, repos.autores, relogio)


@pytest.fixture
def usuario_service(repos: SimpleNamespace) -> UsuarioService:
    return UsuarioService(repos.usuarios, repos.emprestimos)


@pytest.fixture
def multa_service(
    repos: SimpleNamespace, politica: PoliticaBiblioteca, relogio: RelogioFixo
) -> MultaService:
    return MultaService(repos.multas, politica, relogio)


@pytest.fixture
def reserva_service(repos: SimpleNamespace, relogio: RelogioFixo) -> ReservaService:
    return ReservaService(repos.reservas, repos.livros, repos.usuarios, relogio)


@pytest.fixture
def emprestimo_service(
    repos: SimpleNamespace,
    multa_service: MultaService,
    reserva_service: ReservaService,
    politica: PoliticaBiblioteca,
    relogio: RelogioFixo,
) -> EmprestimoService:
    return EmprestimoService(
        livros=repos.livros,
        usuarios=repos.usuarios,
        emprestimos=repos.emprestimos,
        multas=multa_service,
        reservas=reserva_service,
        politica=politica,
        relogio=relogio,
    )


@pytest.fixture
def livro_factory(livro_service: LivroService) -> Callable[..., Livro]:
    """Cadastra um livro com ISBN único: ``livro_factory(exemplares=2)``."""

    def criar(titulo: str = "Dom Casmurro", exemplares: int = 1) -> Livro:
        return livro_service.cadastrar_livro(titulo, gerar_isbn(), 1899, [], exemplares)

    return criar


@pytest.fixture
def usuario_factory(usuario_service: UsuarioService) -> Callable[..., Usuario]:
    """Cadastra um usuário com e-mail único: ``usuario_factory(tipo=TipoUsuario.PROFESSOR)``."""

    def criar(nome: str = "Ana Souza", tipo: TipoUsuario = TipoUsuario.ALUNO) -> Usuario:
        return usuario_service.cadastrar(nome, gerar_email(), tipo)

    return criar
