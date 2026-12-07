"""Casos de uso do acervo: autores e livros."""

from datetime import date

from biblioteca.domain.entities import Autor, Livro
from biblioteca.domain.exceptions import (
    DuplicidadeError,
    RecursoNaoEncontradoError,
    ValidacaoError,
)
from biblioteca.domain.politicas import Relogio
from biblioteca.domain.value_objects import ISBN
from biblioteca.repositories.interfaces import AutorRepository, LivroRepository


class LivroService:
    """Cadastro e consulta de livros e autores."""

    def __init__(
        self,
        livros: LivroRepository,
        autores: AutorRepository,
        relogio: Relogio = date.today,
    ) -> None:
        self._livros = livros
        self._autores = autores
        self._relogio = relogio

    def cadastrar_autor(self, nome: str, nacionalidade: str | None = None) -> Autor:
        """Cadastra um autor (nome obrigatório e não vazio)."""
        nome = nome.strip()
        if not nome:
            raise ValidacaoError("O nome do autor é obrigatório")
        return self._autores.adicionar(Autor(nome=nome, nacionalidade=nacionalidade))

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
        titulo = titulo.strip()
        if not titulo:
            raise ValidacaoError("O título do livro é obrigatório")
        if exemplares < 1:
            raise ValidacaoError("O livro deve ter pelo menos 1 exemplar")
        if ano_publicacao > self._relogio().year:
            raise ValidacaoError("O ano de publicação não pode ser futuro")

        isbn_vo = ISBN(isbn)
        if self._livros.obter_por_isbn(isbn_vo.valor) is not None:
            raise DuplicidadeError(f"Já existe um livro com o ISBN {isbn_vo}")

        autores: list[Autor] = []
        for autor_id in dict.fromkeys(autor_ids):
            autor = self._autores.obter_por_id(autor_id)
            if autor is None:
                raise RecursoNaoEncontradoError(f"Autor {autor_id} não encontrado")
            autores.append(autor)

        livro = Livro(
            titulo=titulo,
            isbn=isbn_vo,
            ano_publicacao=ano_publicacao,
            exemplares_total=exemplares,
            exemplares_disponiveis=exemplares,
            autores=autores,
        )
        return self._livros.adicionar(livro)

    def obter(self, livro_id: int) -> Livro:
        """Retorna o livro ou levanta ``RecursoNaoEncontradoError``."""
        livro = self._livros.obter_por_id(livro_id)
        if livro is None:
            raise RecursoNaoEncontradoError(f"Livro {livro_id} não encontrado")
        return livro

    def listar(self, *, somente_disponiveis: bool = False) -> list[Livro]:
        """Lista o acervo."""
        return self._livros.listar(somente_disponiveis=somente_disponiveis)

    def adicionar_exemplares(self, livro_id: int, quantidade: int) -> Livro:
        """Aumenta o total e o disponível de exemplares (``quantidade >= 1``)."""
        livro = self.obter(livro_id)
        livro.adicionar_exemplares(quantidade)
        return self._livros.atualizar(livro)
