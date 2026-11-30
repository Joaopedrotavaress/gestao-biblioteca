"""Repositório SQLAlchemy de usuários."""

from sqlalchemy.orm import Session

from biblioteca.domain.entities import Usuario


class SqlAlchemyUsuarioRepository:
    """Implementa :class:`~biblioteca.repositories.interfaces.UsuarioRepository`."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def adicionar(self, usuario: Usuario) -> Usuario:
        """Persiste o usuário e retorna-o com ``id`` preenchido."""
        # TODO(#16)
        raise NotImplementedError

    def obter_por_id(self, usuario_id: int) -> Usuario | None:
        """Busca por id."""
        # TODO(#16)
        raise NotImplementedError

    def obter_por_email(self, email: str) -> Usuario | None:
        """Busca pelo e-mail normalizado."""
        # TODO(#16)
        raise NotImplementedError

    def listar(self) -> list[Usuario]:
        """Lista todos os usuários."""
        # TODO(#16)
        raise NotImplementedError

    def atualizar(self, usuario: Usuario) -> Usuario:
        """Atualiza os dados do usuário."""
        # TODO(#16)
        raise NotImplementedError
