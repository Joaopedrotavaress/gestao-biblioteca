"""Testes de integração dos repositórios SQLAlchemy, do ``init_db`` e do seed."""

from collections.abc import Iterator
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import inspect
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from biblioteca.config import Settings
from biblioteca.domain.entities import Autor, Emprestimo, Livro, Multa, Reserva, Usuario
from biblioteca.domain.exceptions import RecursoNaoEncontradoError
from biblioteca.domain.value_objects import ISBN, Email
from biblioteca.infra.database import build_engine, build_session_factory, init_db
from biblioteca.infra.seed import popular_dados_demo
from biblioteca.main import create_app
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


@pytest.fixture
def session() -> Iterator[Session]:
    engine = build_engine("sqlite:///:memory:")
    init_db(engine)
    with build_session_factory(engine)() as sessao:
        yield sessao


def _livro(isbn: str = "9788535914849") -> Livro:
    return Livro("Dom Casmurro", ISBN(isbn), 1899, 2, 2)


def test_init_db_cria_todas_as_tabelas_e_e_idempotente() -> None:
    engine = build_engine("sqlite:///:memory:")

    init_db(engine)
    init_db(engine)

    assert set(inspect(engine).get_table_names()) == {
        "autores",
        "livros",
        "livro_autor",
        "usuarios",
        "emprestimos",
        "reservas",
        "multas",
    }


def test_repositorio_de_livros_e_autores(session: Session) -> None:
    autores, livros = SqlAlchemyAutorRepository(session), SqlAlchemyLivroRepository(session)
    autor = autores.adicionar(Autor("Machado de Assis", "Brasil"))
    livro = _livro()
    livro.autores = [autor]

    livros.adicionar(livro)
    session.commit()

    assert autores.listar() == [autor]
    assert autores.obter_por_id(autor.id or 0) == autor
    assert autores.obter_por_id(99) is None
    assert livros.obter_por_id(livro.id or 0) == livro
    assert livros.obter_por_isbn("9788535914849") == livro
    assert livros.obter_por_isbn("9780306406157") is None

    livro.exemplares_disponiveis = 0
    livro.autores = []
    livros.atualizar(livro)

    assert livros.listar(somente_disponiveis=True) == []
    assert livros.listar()[0].autores == []

    livros.remover(livro.id or 0)

    assert livros.listar() == []
    with pytest.raises(RecursoNaoEncontradoError):
        livros.remover(livro.id or 0)
    with pytest.raises(RecursoNaoEncontradoError):
        livros.atualizar(livro)


def test_banco_garante_isbn_e_email_unicos(session: Session) -> None:
    SqlAlchemyLivroRepository(session).adicionar(_livro())
    with pytest.raises(IntegrityError):
        SqlAlchemyLivroRepository(session).adicionar(_livro())
    session.rollback()

    usuarios = SqlAlchemyUsuarioRepository(session)
    usuarios.adicionar(Usuario("Ana", Email("ana@exemplo.com")))
    with pytest.raises(IntegrityError):
        usuarios.adicionar(Usuario("Outra", Email("ana@exemplo.com")))


def test_repositorios_de_usuario_emprestimo_reserva_e_multa(session: Session) -> None:
    usuarios = SqlAlchemyUsuarioRepository(session)
    emprestimos = SqlAlchemyEmprestimoRepository(session)
    reservas = SqlAlchemyReservaRepository(session)
    multas = SqlAlchemyMultaRepository(session)
    livro = SqlAlchemyLivroRepository(session).adicionar(_livro())
    usuario = usuarios.adicionar(Usuario("Ana", Email("ana@exemplo.com")))
    assert livro.id is not None
    assert usuario.id is not None

    usuario.desativar()
    usuarios.atualizar(usuario)
    assert usuarios.obter_por_email("ana@exemplo.com") == usuario
    assert usuarios.obter_por_id(usuario.id) == usuario
    assert usuarios.listar() == [usuario]

    emprestimo = emprestimos.adicionar(
        Emprestimo(livro.id, usuario.id, date(2026, 3, 1), date(2026, 3, 15))
    )
    assert emprestimo.id is not None
    assert emprestimos.contar_ativos_por_usuario(usuario.id) == 1
    emprestimo.registrar_devolucao(date(2026, 3, 20))
    emprestimos.atualizar(emprestimo)
    assert emprestimos.obter_por_id(emprestimo.id) == emprestimo
    assert emprestimos.listar_ativos_por_usuario(usuario.id) == []
    assert emprestimos.contar_ativos_por_usuario(usuario.id) == 0

    primeira = reservas.adicionar(Reserva(livro.id, usuario.id, date(2026, 3, 2)))
    segunda = reservas.adicionar(Reserva(livro.id, usuario.id, date(2026, 3, 1)))
    assert reservas.listar_ativas_por_livro(livro.id) == [primeira, segunda]  # ordem de chegada
    primeira.cancelar()
    reservas.atualizar(primeira)
    assert reservas.listar_ativas_por_livro(livro.id) == [segunda]
    assert reservas.obter_por_id(primeira.id or 0) == primeira

    multa = multas.adicionar(Multa(emprestimo.id, usuario.id, Decimal("5.50"), date(2026, 3, 20)))
    assert multas.listar_pendentes_por_usuario(usuario.id) == [multa]
    multa.pagar(date(2026, 3, 21))
    multas.atualizar(multa)
    assert multas.obter_por_id(multa.id or 0) == multa
    assert multas.listar_por_usuario(usuario.id)[0].valor == Decimal("5.50")
    assert multas.listar_pendentes_por_usuario(usuario.id) == []


def test_atualizar_inexistente_levanta_erro(session: Session) -> None:
    usuario = Usuario("Ana", Email("ana@exemplo.com"), id=99)
    emprestimo = Emprestimo(1, 1, date(2026, 3, 1), date(2026, 3, 15), id=99)
    reserva = Reserva(1, 1, date(2026, 3, 1), id=99)
    multa = Multa(1, 1, Decimal("1.00"), date(2026, 3, 1), id=99)

    with pytest.raises(RecursoNaoEncontradoError):
        SqlAlchemyUsuarioRepository(session).atualizar(usuario)
    with pytest.raises(RecursoNaoEncontradoError):
        SqlAlchemyEmprestimoRepository(session).atualizar(emprestimo)
    with pytest.raises(RecursoNaoEncontradoError):
        SqlAlchemyReservaRepository(session).atualizar(reserva)
    with pytest.raises(RecursoNaoEncontradoError):
        SqlAlchemyMultaRepository(session).atualizar(multa)


def test_seed_popula_apenas_banco_vazio() -> None:
    engine = build_engine("sqlite:///:memory:")
    init_db(engine)
    factory = build_session_factory(engine)

    assert popular_dados_demo(factory) is True
    assert popular_dados_demo(factory) is False

    with factory() as sessao:
        assert len(SqlAlchemyLivroRepository(sessao).listar()) == 3
        assert len(SqlAlchemyUsuarioRepository(sessao).listar()) == 2


def test_dados_persistem_entre_reinicios_e_seed_na_inicializacao(tmp_path: Path) -> None:
    settings = Settings(
        app_env="test", database_url=f"sqlite:///{tmp_path / 'biblioteca.db'}", seed_demo=True
    )

    with TestClient(create_app(settings)) as client:
        assert len(client.get("/livros").json()) == 3
        client.post("/usuarios", json={"nome": "Novo", "email": "novo@exemplo.com"})

    with TestClient(create_app(settings)) as client:
        assert len(client.get("/livros").json()) == 3
        assert len(client.get("/usuarios").json()) == 3
