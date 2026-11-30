"""Entidade Reserva (fila de espera por um livro indisponível)."""

from dataclasses import dataclass
from datetime import date
from enum import StrEnum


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
        # TODO(#13)
        raise NotImplementedError

    def atender(self) -> None:
        """Marca como atendida; só reservas ativas podem ser atendidas."""
        # TODO(#13)
        raise NotImplementedError

    def cancelar(self) -> None:
        """Marca como cancelada; só reservas ativas podem ser canceladas."""
        # TODO(#13)
        raise NotImplementedError
