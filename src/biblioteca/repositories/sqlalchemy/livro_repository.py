"""Repositórios SQLAlchemy de livros e autores."""

from sqlalchemy.orm import Session

from biblioteca.domain.entities import Autor, Livro


class SqlAlchemyAutorRepository:
    """Implementa :class:`~biblioteca.repositories.interfaces.AutorRepository`."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def adicionar(self, autor: Autor) -> Autor:
        """Persiste o autor e retorna-o com ``id`` preenchido."""
        # TODO(#16)
        raise NotImplementedError

    def obter_por_id(self, autor_id: int) -> Autor | None:
        """Busca por id."""
        # TODO(#16)
        raise NotImplementedError

    def listar(self) -> list[Autor]:
        """Lista todos os autores."""
        # TODO(#16)
        raise NotImplementedError


class SqlAlchemyLivroRepository:
    """Implementa :class:`~biblioteca.repositories.interfaces.LivroRepository`."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def adicionar(self, livro: Livro) -> Livro:
        """Persiste o livro e retorna-o com ``id`` preenchido."""
        # TODO(#16)
        raise NotImplementedError

    def obter_por_id(self, livro_id: int) -> Livro | None:
        """Busca por id."""
        # TODO(#16)
        raise NotImplementedError

    def obter_por_isbn(self, isbn: str) -> Livro | None:
        """Busca pelo ISBN normalizado."""
        # TODO(#16)
        raise NotImplementedError

    def listar(self, *, somente_disponiveis: bool = False) -> list[Livro]:
        """Lista livros, opcionalmente só os com exemplar disponível."""
        # TODO(#16)
        raise NotImplementedError

    def atualizar(self, livro: Livro) -> Livro:
        """Atualiza os dados (inclusive estoque)."""
        # TODO(#16)
        raise NotImplementedError

    def remover(self, livro_id: int) -> None:
        """Remove o livro."""
        # TODO(#16)
        raise NotImplementedError
