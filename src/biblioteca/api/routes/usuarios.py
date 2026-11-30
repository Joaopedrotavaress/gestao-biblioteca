"""Rotas de usuários."""

from fastapi import APIRouter, status

from biblioteca.api.dependencies import EmprestimoServiceDep, MultaServiceDep, UsuarioServiceDep
from biblioteca.api.schemas.emprestimo import EmprestimoRead, MultaRead
from biblioteca.api.schemas.usuario import UsuarioCreate, UsuarioRead

router = APIRouter(prefix="/usuarios", tags=["usuarios"])


@router.post("", response_model=UsuarioRead, status_code=status.HTTP_201_CREATED)
def criar_usuario(dados: UsuarioCreate, service: UsuarioServiceDep) -> UsuarioRead:
    """Cadastra um usuário (409 se e-mail duplicado)."""
    # TODO(#17)
    raise NotImplementedError


@router.get("", response_model=list[UsuarioRead])
def listar_usuarios(service: UsuarioServiceDep) -> list[UsuarioRead]:
    """Lista usuários."""
    # TODO(#17)
    raise NotImplementedError


@router.get("/{usuario_id}", response_model=UsuarioRead)
def obter_usuario(usuario_id: int, service: UsuarioServiceDep) -> UsuarioRead:
    """Detalhe de um usuário."""
    # TODO(#17)
    raise NotImplementedError


@router.get("/{usuario_id}/emprestimos", response_model=list[EmprestimoRead])
def listar_emprestimos_do_usuario(
    usuario_id: int, service: EmprestimoServiceDep
) -> list[EmprestimoRead]:
    """Empréstimos ativos do usuário."""
    # TODO(#17)
    raise NotImplementedError


@router.get("/{usuario_id}/multas", response_model=list[MultaRead])
def listar_multas_do_usuario(usuario_id: int, service: MultaServiceDep) -> list[MultaRead]:
    """Multas do usuário."""
    # TODO(#17)
    raise NotImplementedError
