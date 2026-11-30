"""Repositório SQLAlchemy de reservas."""

from sqlalchemy.orm import Session

from biblioteca.domain.entities import Reserva


class SqlAlchemyReservaRepository:
    """Implementa :class:`~biblioteca.repositories.interfaces.ReservaRepository`."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def adicionar(self, reserva: Reserva) -> Reserva:
        """Persiste a reserva."""
        # TODO(#16)
        raise NotImplementedError

    def obter_por_id(self, reserva_id: int) -> Reserva | None:
        """Busca por id."""
        # TODO(#16)
        raise NotImplementedError

    def listar_ativas_por_livro(self, livro_id: int) -> list[Reserva]:
        """Reservas ativas do livro ordenadas por data/id (FIFO)."""
        # TODO(#16)
        raise NotImplementedError

    def atualizar(self, reserva: Reserva) -> Reserva:
        """Atualiza o status da reserva."""
        # TODO(#16)
        raise NotImplementedError
