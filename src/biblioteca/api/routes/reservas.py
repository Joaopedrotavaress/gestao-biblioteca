"""Rotas de reservas."""

from fastapi import APIRouter, status

from biblioteca.api.dependencies import ReservaServiceDep
from biblioteca.api.schemas.emprestimo import ReservaCreate, ReservaRead

router = APIRouter(prefix="/reservas", tags=["reservas"])


@router.post("", response_model=ReservaRead, status_code=status.HTTP_201_CREATED)
def criar_reserva(dados: ReservaCreate, service: ReservaServiceDep) -> ReservaRead:
    """Entra na fila de reserva de um livro indisponível."""
    # TODO(#17)
    raise NotImplementedError


@router.delete("/{reserva_id}", response_model=ReservaRead)
def cancelar_reserva(reserva_id: int, service: ReservaServiceDep) -> ReservaRead:
    """Cancela uma reserva ativa."""
    # TODO(#17)
    raise NotImplementedError
