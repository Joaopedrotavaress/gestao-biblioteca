"""Modelos ORM (SQLAlchemy 2, estilo ``Mapped``).

Os modelos são separados das entidades de domínio: os repositórios fazem o
mapeamento modelo <-> entidade, mantendo o domínio livre de dependência do ORM.

Valores monetários são gravados em centavos (inteiro) para não depender do
suporte a ``Decimal`` do banco (o SQLite não tem tipo decimal nativo).
"""

from datetime import date

from sqlalchemy import CheckConstraint, Column, ForeignKey, Index, String, Table
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Base declarativa de todos os modelos."""


#: Associação N:N entre livros e autores.
livro_autor = Table(
    "livro_autor",
    Base.metadata,
    Column("livro_id", ForeignKey("livros.id", ondelete="CASCADE"), primary_key=True),
    Column("autor_id", ForeignKey("autores.id", ondelete="CASCADE"), primary_key=True),
)


class AutorModel(Base):
    """Tabela ``autores``."""

    __tablename__ = "autores"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(200))
    nacionalidade: Mapped[str | None] = mapped_column(String(100), default=None)


class LivroModel(Base):
    """Tabela ``livros``."""

    __tablename__ = "livros"
    __table_args__ = (
        CheckConstraint("exemplares_total >= 1", name="ck_livros_total_positivo"),
        CheckConstraint(
            "exemplares_disponiveis >= 0 AND exemplares_disponiveis <= exemplares_total",
            name="ck_livros_disponiveis_no_intervalo",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    titulo: Mapped[str] = mapped_column(String(300))
    isbn: Mapped[str] = mapped_column(String(13), unique=True)
    ano_publicacao: Mapped[int]
    exemplares_total: Mapped[int] = mapped_column(default=1)
    exemplares_disponiveis: Mapped[int] = mapped_column(default=1)
    autores: Mapped[list[AutorModel]] = relationship(secondary=livro_autor, lazy="selectin")


class UsuarioModel(Base):
    """Tabela ``usuarios``."""

    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(200))
    email: Mapped[str] = mapped_column(String(254), unique=True)
    tipo: Mapped[str] = mapped_column(String(20), default="aluno")
    ativo: Mapped[bool] = mapped_column(default=True)


class EmprestimoModel(Base):
    """Tabela ``emprestimos``."""

    __tablename__ = "emprestimos"
    __table_args__ = (Index("ix_emprestimos_usuario_status", "usuario_id", "status"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    livro_id: Mapped[int] = mapped_column(ForeignKey("livros.id"))
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"))
    data_emprestimo: Mapped[date]
    data_prevista_devolucao: Mapped[date]
    data_devolucao: Mapped[date | None] = mapped_column(default=None)
    renovacoes: Mapped[int] = mapped_column(default=0)
    status: Mapped[str] = mapped_column(String(20), default="ativo")


class ReservaModel(Base):
    """Tabela ``reservas``."""

    __tablename__ = "reservas"
    __table_args__ = (Index("ix_reservas_livro_status", "livro_id", "status"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    livro_id: Mapped[int] = mapped_column(ForeignKey("livros.id"))
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"))
    data_reserva: Mapped[date]
    status: Mapped[str] = mapped_column(String(20), default="ativa")


class MultaModel(Base):
    """Tabela ``multas``."""

    __tablename__ = "multas"
    __table_args__ = (Index("ix_multas_usuario", "usuario_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    emprestimo_id: Mapped[int] = mapped_column(ForeignKey("emprestimos.id"))
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"))
    valor_centavos: Mapped[int]
    data_geracao: Mapped[date]
    data_pagamento: Mapped[date | None] = mapped_column(default=None)
