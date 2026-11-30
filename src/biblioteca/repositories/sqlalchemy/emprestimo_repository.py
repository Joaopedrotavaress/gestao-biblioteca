"""Repositório SQLAlchemy de empréstimos."""

from sqlalchemy.orm import Session

from biblioteca.domain.entities import Emprestimo


class SqlAlchemyEmprestimoRepository:
    """Implementa :class:`~biblioteca.repositories.interfaces.EmprestimoRepository`."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def adicionar(self, emprestimo: Emprestimo) -> Emprestimo:
        """Persiste o empréstimo."""
        # TODO(#16)
        raise NotImplementedError

    def obter_por_id(self, emprestimo_id: int) -> Emprestimo | None:
        """Busca por id."""
        # TODO(#16)
        raise NotImplementedError

    def listar_ativos_por_usuario(self, usuario_id: int) -> list[Emprestimo]:
        """Empréstimos ainda não devolvidos do usuário."""
        # TODO(#16)
        raise NotImplementedError

    def contar_ativos_por_usuario(self, usuario_id: int) -> int:
        """Quantidade de empréstimos ativos (para a regra de limite)."""
        # TODO(#16)
        raise NotImplementedError

    def atualizar(self, emprestimo: Emprestimo) -> Emprestimo:
        """Atualiza (devolução/renovação)."""
        # TODO(#16)
        raise NotImplementedError
