"""Repositório SQLAlchemy de reservas."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from biblioteca.domain.entities import Reserva, StatusReserva
from biblioteca.domain.exceptions import RecursoNaoEncontradoError
from biblioteca.infra.models import ReservaModel


def _para_entidade(modelo: ReservaModel) -> Reserva:
    return Reserva(
        livro_id=modelo.livro_id,
        usuario_id=modelo.usuario_id,
        data_reserva=modelo.data_reserva,
        status=StatusReserva(modelo.status),
        id=modelo.id,
    )


class SqlAlchemyReservaRepository:
    """Implementa :class:`~biblioteca.repositories.interfaces.ReservaRepository`."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def adicionar(self, reserva: Reserva) -> Reserva:
        """Persiste a reserva."""
        modelo = ReservaModel(
            livro_id=reserva.livro_id,
            usuario_id=reserva.usuario_id,
            data_reserva=reserva.data_reserva,
            status=reserva.status.value,
        )
        self._session.add(modelo)
        self._session.flush()
        reserva.id = modelo.id
        return reserva

    def obter_por_id(self, reserva_id: int) -> Reserva | None:
        """Busca por id."""
        modelo = self._session.get(ReservaModel, reserva_id)
        return _para_entidade(modelo) if modelo else None

    def listar_ativas_por_livro(self, livro_id: int) -> list[Reserva]:
        """Reservas ativas do livro em ordem de chegada (FIFO, pelo id)."""
        consulta = (
            select(ReservaModel)
            .where(
                ReservaModel.livro_id == livro_id,
                ReservaModel.status == StatusReserva.ATIVA.value,
            )
            .order_by(ReservaModel.id)
        )
        return [_para_entidade(m) for m in self._session.scalars(consulta)]

    def atualizar(self, reserva: Reserva) -> Reserva:
        """Atualiza o status da reserva."""
        modelo = self._session.get(ReservaModel, reserva.id) if reserva.id is not None else None
        if modelo is None:
            raise RecursoNaoEncontradoError(f"Reserva {reserva.id} não encontrada")
        modelo.status = reserva.status.value
        self._session.flush()
        return reserva
