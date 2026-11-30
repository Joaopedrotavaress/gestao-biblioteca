"""Modelos ORM (SQLAlchemy 2, estilo ``Mapped``).

Os modelos são separados das entidades de domínio: os repositórios fazem o
mapeamento modelo <-> entidade, mantendo o domínio livre de dependência do ORM.

TODO(#15): completar colunas, relacionamentos (livro_autor N:N), constraints
(ISBN e e-mail únicos) e índices.
"""

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Base declarativa de todos os modelos."""


class AutorModel(Base):
    """Tabela ``autores``."""

    __tablename__ = "autores"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(200))


class LivroModel(Base):
    """Tabela ``livros``."""

    __tablename__ = "livros"

    id: Mapped[int] = mapped_column(primary_key=True)
    titulo: Mapped[str] = mapped_column(String(300))
    isbn: Mapped[str] = mapped_column(String(13), unique=True)


class UsuarioModel(Base):
    """Tabela ``usuarios``."""

    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(200))
    email: Mapped[str] = mapped_column(String(254), unique=True)


class EmprestimoModel(Base):
    """Tabela ``emprestimos``."""

    __tablename__ = "emprestimos"

    id: Mapped[int] = mapped_column(primary_key=True)
    livro_id: Mapped[int] = mapped_column(ForeignKey("livros.id"))
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"))


class ReservaModel(Base):
    """Tabela ``reservas``."""

    __tablename__ = "reservas"

    id: Mapped[int] = mapped_column(primary_key=True)
    livro_id: Mapped[int] = mapped_column(ForeignKey("livros.id"))
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"))


class MultaModel(Base):
    """Tabela ``multas``."""

    __tablename__ = "multas"

    id: Mapped[int] = mapped_column(primary_key=True)
    emprestimo_id: Mapped[int] = mapped_column(ForeignKey("emprestimos.id"))
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"))
