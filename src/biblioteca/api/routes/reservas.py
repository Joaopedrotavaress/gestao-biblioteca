"""Rotas de reservas."""

from fastapi import APIRouter, status

from biblioteca.api.dependencies import ReservaServiceDep
from biblioteca.api.errors import RESPOSTAS_DE_ERRO
from biblioteca.api.schemas.emprestimo import ReservaCreate, ReservaRead

router = APIRouter(prefix="/reservas", tags=["reservas"], responses=RESPOSTAS_DE_ERRO)


@router.post("", response_model=ReservaRead, status_code=status.HTTP_201_CREATED)
def criar_reserva(dados: ReservaCreate, service: ReservaServiceDep) -> ReservaRead:
    """Entra na fila de reserva de um livro indisponível."""
    return ReservaRead.model_validate(service.reservar(dados.usuario_id, dados.livro_id))


@router.delete("/{reserva_id}", response_model=ReservaRead)
def cancelar_reserva(reserva_id: int, service: ReservaServiceDep) -> ReservaRead:
    """Cancela uma reserva ativa."""
    return ReservaRead.model_validate(service.cancelar(reserva_id))
