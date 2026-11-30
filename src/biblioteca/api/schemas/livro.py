"""DTOs de livros e autores.

TODO(#17): adicionar exemplos (``json_schema_extra``) para o OpenAPI e
métodos de conversão a partir das entidades de domínio.
"""

from pydantic import BaseModel, ConfigDict, Field


class AutorCreate(BaseModel):
    """Entrada para cadastro de autor."""

    nome: str = Field(min_length=1, max_length=200)
    nacionalidade: str | None = None


class AutorRead(AutorCreate):
    """Saída de autor."""

    model_config = ConfigDict(from_attributes=True)
    id: int


class LivroCreate(BaseModel):
    """Entrada para cadastro de livro."""

    titulo: str = Field(min_length=1, max_length=300)
    isbn: str = Field(description="ISBN-13, com ou sem hífens")
    ano_publicacao: int = Field(ge=1450)
    autor_ids: list[int] = Field(default_factory=list)
    exemplares: int = Field(default=1, ge=1)


class LivroRead(BaseModel):
    """Saída de livro."""

    model_config = ConfigDict(from_attributes=True)
    id: int
    titulo: str
    isbn: str
    ano_publicacao: int
    exemplares_total: int
    exemplares_disponiveis: int
    autores: list[AutorRead] = Field(default_factory=list)
