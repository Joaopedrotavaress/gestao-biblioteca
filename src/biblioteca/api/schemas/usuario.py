"""DTOs de usuários.

TODO(#17): exemplos para o OpenAPI.
"""

from pydantic import BaseModel, ConfigDict, Field

from biblioteca.domain.entities import TipoUsuario


class UsuarioCreate(BaseModel):
    """Entrada para cadastro de usuário."""

    nome: str = Field(min_length=1, max_length=200)
    email: str = Field(max_length=254)
    tipo: TipoUsuario = TipoUsuario.ALUNO


class UsuarioRead(BaseModel):
    """Saída de usuário."""

    model_config = ConfigDict(from_attributes=True)
    id: int
    nome: str
    email: str
    tipo: TipoUsuario
    ativo: bool
