"""Repositório SQLAlchemy de multas."""

from sqlalchemy.orm import Session

from biblioteca.domain.entities import Multa


class SqlAlchemyMultaRepository:
    """Implementa :class:`~biblioteca.repositories.interfaces.MultaRepository`."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def adicionar(self, multa: Multa) -> Multa:
        """Persiste a multa."""
        # TODO(#16)
        raise NotImplementedError

    def obter_por_id(self, multa_id: int) -> Multa | None:
        """Busca por id."""
        # TODO(#16)
        raise NotImplementedError

    def listar_por_usuario(self, usuario_id: int) -> list[Multa]:
        """Todas as multas do usuário."""
        # TODO(#16)
        raise NotImplementedError

    def listar_pendentes_por_usuario(self, usuario_id: int) -> list[Multa]:
        """Multas ainda não pagas do usuário."""
        # TODO(#16)
        raise NotImplementedError

    def atualizar(self, multa: Multa) -> Multa:
        """Atualiza (pagamento)."""
        # TODO(#16)
        raise NotImplementedError
