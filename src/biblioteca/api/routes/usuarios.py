"""Rotas de usuários."""

from fastapi import APIRouter, status

from biblioteca.api.dependencies import EmprestimoServiceDep, MultaServiceDep, UsuarioServiceDep
from biblioteca.api.errors import RESPOSTAS_DE_ERRO
from biblioteca.api.schemas.emprestimo import EmprestimoRead, MultaRead
from biblioteca.api.schemas.usuario import UsuarioCreate, UsuarioRead

router = APIRouter(prefix="/usuarios", tags=["usuarios"], responses=RESPOSTAS_DE_ERRO)


@router.post("", response_model=UsuarioRead, status_code=status.HTTP_201_CREATED)
def criar_usuario(dados: UsuarioCreate, service: UsuarioServiceDep) -> UsuarioRead:
    """Cadastra um usuário (409 se e-mail duplicado)."""
    return UsuarioRead.de_entidade(service.cadastrar(dados.nome, dados.email, dados.tipo))


@router.get("", response_model=list[UsuarioRead])
def listar_usuarios(service: UsuarioServiceDep) -> list[UsuarioRead]:
    """Lista usuários."""
    return [UsuarioRead.de_entidade(u) for u in service.listar()]


@router.get("/{usuario_id}", response_model=UsuarioRead)
def obter_usuario(usuario_id: int, service: UsuarioServiceDep) -> UsuarioRead:
    """Detalhe de um usuário."""
    return UsuarioRead.de_entidade(service.obter(usuario_id))


@router.post("/{usuario_id}/desativacao", response_model=UsuarioRead)
def desativar_usuario(usuario_id: int, service: UsuarioServiceDep) -> UsuarioRead:
    """Desativa o usuário (409 se ele tiver empréstimos ativos)."""
    return UsuarioRead.de_entidade(service.desativar(usuario_id))


@router.get("/{usuario_id}/emprestimos", response_model=list[EmprestimoRead])
def listar_emprestimos_do_usuario(
    usuario_id: int, service: EmprestimoServiceDep
) -> list[EmprestimoRead]:
    """Empréstimos ativos do usuário."""
    return [EmprestimoRead.model_validate(e) for e in service.listar_ativos(usuario_id)]


@router.get("/{usuario_id}/multas", response_model=list[MultaRead])
def listar_multas_do_usuario(
    usuario_id: int, usuarios: UsuarioServiceDep, service: MultaServiceDep
) -> list[MultaRead]:
    """Multas do usuário."""
    usuarios.obter(usuario_id)
    return [MultaRead.model_validate(m) for m in service.listar_do_usuario(usuario_id)]
