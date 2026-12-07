"""Entidade Reserva (fila de espera por um livro indisponível)."""

from dataclasses import dataclass
from datetime import date
from enum import StrEnum

from biblioteca.domain.exceptions import ReservaInvalidaError


class StatusReserva(StrEnum):
    """Situação da reserva."""

    ATIVA = "ativa"
    ATENDIDA = "atendida"
    CANCELADA = "cancelada"


@dataclass(slots=True)
class Reserva:
    """Reserva de um livro por um usuário, atendida por ordem de chegada (FIFO)."""

    livro_id: int
    usuario_id: int
    data_reserva: date
    status: StatusReserva = StatusReserva.ATIVA
    id: int | None = None

    def esta_ativa(self) -> bool:
        """``True`` se a reserva ainda aguarda na fila."""
        return self.status is StatusReserva.ATIVA

    def atender(self) -> None:
        """Marca como atendida; só reservas ativas podem ser atendidas."""
        if not self.esta_ativa():
            raise ReservaInvalidaError("Somente reservas ativas podem ser atendidas")
        self.status = StatusReserva.ATENDIDA

    def cancelar(self) -> None:
        """Marca como cancelada; só reservas ativas podem ser canceladas."""
        if not self.esta_ativa():
            raise ReservaInvalidaError("Somente reservas ativas podem ser canceladas")
        self.status = StatusReserva.CANCELADA
