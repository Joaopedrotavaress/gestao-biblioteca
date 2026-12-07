"""DTOs de usuários."""

from typing import Self

from pydantic import BaseModel, ConfigDict, Field

from biblioteca.domain.entities import TipoUsuario, Usuario


class UsuarioCreate(BaseModel):
    """Entrada para cadastro de usuário."""

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [{"nome": "Ana Souza", "email": "ana@exemplo.com", "tipo": "aluno"}]
        }
    )

    nome: str = Field(min_length=1, max_length=200)
    email: str = Field(max_length=254)
    tipo: TipoUsuario = TipoUsuario.ALUNO


class UsuarioRead(BaseModel):
    """Saída de usuário."""

    id: int
    nome: str
    email: str
    tipo: TipoUsuario
    ativo: bool

    @classmethod
    def de_entidade(cls, usuario: Usuario) -> Self:
        """Converte a entidade de domínio."""
        assert usuario.id is not None
        return cls(
            id=usuario.id,
            nome=usuario.nome,
            email=usuario.email.valor,
            tipo=usuario.tipo,
            ativo=usuario.ativo,
        )
