"""Rotas de empréstimos, devoluções e renovações."""

from fastapi import APIRouter, status

from biblioteca.api.dependencies import EmprestimoServiceDep
from biblioteca.api.errors import RESPOSTAS_DE_ERRO
from biblioteca.api.schemas.emprestimo import EmprestimoCreate, EmprestimoRead

router = APIRouter(prefix="/emprestimos", tags=["emprestimos"], responses=RESPOSTAS_DE_ERRO)


@router.post("", response_model=EmprestimoRead, status_code=status.HTTP_201_CREATED)
def criar_emprestimo(dados: EmprestimoCreate, service: EmprestimoServiceDep) -> EmprestimoRead:
    """Empresta um livro (409 se indisponível, limite excedido ou multa pendente)."""
    return EmprestimoRead.model_validate(service.emprestar(dados.usuario_id, dados.livro_id))


@router.post("/{emprestimo_id}/devolucao", response_model=EmprestimoRead)
def devolver(emprestimo_id: int, service: EmprestimoServiceDep) -> EmprestimoRead:
    """Registra a devolução (gera multa se atrasado)."""
    return EmprestimoRead.model_validate(service.devolver(emprestimo_id))


@router.post("/{emprestimo_id}/renovacao", response_model=EmprestimoRead)
def renovar(emprestimo_id: int, service: EmprestimoServiceDep) -> EmprestimoRead:
    """Renova o prazo do empréstimo."""
    return EmprestimoRead.model_validate(service.renovar(emprestimo_id))
