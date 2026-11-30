"""Casos de uso do acervo: autores e livros."""

from biblioteca.domain.entities import Autor, Livro
from biblioteca.repositories.interfaces import AutorRepository, LivroRepository


class LivroService:
    """Cadastro e consulta de livros e autores."""

    def __init__(self, livros: LivroRepository, autores: AutorRepository) -> None:
        self._livros = livros
        self._autores = autores

    def cadastrar_autor(self, nome: str, nacionalidade: str | None = None) -> Autor:
        """Cadastra um autor (nome obrigatório e não vazio)."""
        # TODO(#14)
        raise NotImplementedError

    def cadastrar_livro(
        self,
        titulo: str,
        isbn: str,
        ano_publicacao: int,
        autor_ids: list[int],
        exemplares: int = 1,
    ) -> Livro:
        """Cadastra um livro.

        Regras: ISBN válido e único (``DuplicidadeError``), autores existentes
        (``RecursoNaoEncontradoError``), ``exemplares >= 1``, ano não futuro.
        """
        # TODO(#14)
        raise NotImplementedError

    def obter(self, livro_id: int) -> Livro:
        """Retorna o livro ou levanta ``RecursoNaoEncontradoError``."""
        # TODO(#14)
        raise NotImplementedError

    def listar(self, *, somente_disponiveis: bool = False) -> list[Livro]:
        """Lista o acervo."""
        # TODO(#14)
        raise NotImplementedError

    def adicionar_exemplares(self, livro_id: int, quantidade: int) -> Livro:
        """Aumenta o total e o disponível de exemplares (``quantidade >= 1``)."""
        # TODO(#14)
        raise NotImplementedError
