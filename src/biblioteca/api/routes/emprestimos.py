"""Rotas de empréstimos, devoluções e renovações."""

from fastapi import APIRouter, status

from biblioteca.api.dependencies import EmprestimoServiceDep
from biblioteca.api.schemas.emprestimo import EmprestimoCreate, EmprestimoRead

router = APIRouter(prefix="/emprestimos", tags=["emprestimos"])


@router.post("", response_model=EmprestimoRead, status_code=status.HTTP_201_CREATED)
def criar_emprestimo(dados: EmprestimoCreate, service: EmprestimoServiceDep) -> EmprestimoRead:
    """Empresta um livro (409 se indisponível, limite excedido ou multa pendente)."""
    # TODO(#17)
    raise NotImplementedError


@router.post("/{emprestimo_id}/devolucao", response_model=EmprestimoRead)
def devolver(emprestimo_id: int, service: EmprestimoServiceDep) -> EmprestimoRead:
    """Registra a devolução (gera multa se atrasado)."""
    # TODO(#17)
    raise NotImplementedError


@router.post("/{emprestimo_id}/renovacao", response_model=EmprestimoRead)
def renovar(emprestimo_id: int, service: EmprestimoServiceDep) -> EmprestimoRead:
    """Renova o prazo do empréstimo."""
    # TODO(#17)
    raise NotImplementedError
