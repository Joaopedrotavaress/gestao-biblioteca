"""DTOs de livros e autores."""

from typing import Self

from pydantic import BaseModel, ConfigDict, Field

from biblioteca.domain.entities import Autor, Livro


class AutorCreate(BaseModel):
    """Entrada para cadastro de autor."""

    model_config = ConfigDict(
        json_schema_extra={"examples": [{"nome": "Machado de Assis", "nacionalidade": "Brasil"}]}
    )

    nome: str = Field(min_length=1, max_length=200)
    nacionalidade: str | None = Field(default=None, max_length=100)


class AutorRead(BaseModel):
    """Saída de autor."""

    id: int
    nome: str
    nacionalidade: str | None = None

    @classmethod
    def de_entidade(cls, autor: Autor) -> Self:
        """Converte a entidade de domínio."""
        assert autor.id is not None
        return cls(id=autor.id, nome=autor.nome, nacionalidade=autor.nacionalidade)


class LivroCreate(BaseModel):
    """Entrada para cadastro de livro."""

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "titulo": "Dom Casmurro",
                    "isbn": "978-85-359-1484-9",
                    "ano_publicacao": 1899,
                    "autor_ids": [1],
                    "exemplares": 2,
                }
            ]
        }
    )

    titulo: str = Field(min_length=1, max_length=300)
    isbn: str = Field(description="ISBN-13, com ou sem hífens")
    ano_publicacao: int = Field(ge=1450)
    autor_ids: list[int] = Field(default_factory=list)
    exemplares: int = Field(default=1, ge=1)


class ExemplaresCreate(BaseModel):
    """Entrada para acrescentar exemplares a um livro."""

    quantidade: int = Field(ge=1, examples=[1])


class LivroRead(BaseModel):
    """Saída de livro."""

    id: int
    titulo: str
    isbn: str
    ano_publicacao: int
    exemplares_total: int
    exemplares_disponiveis: int
    autores: list[AutorRead] = Field(default_factory=list)

    @classmethod
    def de_entidade(cls, livro: Livro) -> Self:
        """Converte a entidade de domínio."""
        assert livro.id is not None
        return cls(
            id=livro.id,
            titulo=livro.titulo,
            isbn=livro.isbn.valor,
            ano_publicacao=livro.ano_publicacao,
            exemplares_total=livro.exemplares_total,
            exemplares_disponiveis=livro.exemplares_disponiveis,
            autores=[AutorRead.de_entidade(a) for a in livro.autores],
        )
