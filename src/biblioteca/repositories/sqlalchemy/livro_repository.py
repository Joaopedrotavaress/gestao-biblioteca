"""Repositórios SQLAlchemy de livros e autores."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from biblioteca.domain.entities import Autor, Livro
from biblioteca.domain.exceptions import RecursoNaoEncontradoError
from biblioteca.domain.value_objects import ISBN
from biblioteca.infra.models import AutorModel, LivroModel


def _autor_para_entidade(modelo: AutorModel) -> Autor:
    return Autor(nome=modelo.nome, nacionalidade=modelo.nacionalidade, id=modelo.id)


def _livro_para_entidade(modelo: LivroModel) -> Livro:
    return Livro(
        titulo=modelo.titulo,
        isbn=ISBN(modelo.isbn),
        ano_publicacao=modelo.ano_publicacao,
        exemplares_total=modelo.exemplares_total,
        exemplares_disponiveis=modelo.exemplares_disponiveis,
        autores=[_autor_para_entidade(a) for a in modelo.autores],
        id=modelo.id,
    )


class SqlAlchemyAutorRepository:
    """Implementa :class:`~biblioteca.repositories.interfaces.AutorRepository`."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def adicionar(self, autor: Autor) -> Autor:
        """Persiste o autor e retorna-o com ``id`` preenchido."""
        modelo = AutorModel(nome=autor.nome, nacionalidade=autor.nacionalidade)
        self._session.add(modelo)
        self._session.flush()
        autor.id = modelo.id
        return autor

    def obter_por_id(self, autor_id: int) -> Autor | None:
        """Busca por id."""
        modelo = self._session.get(AutorModel, autor_id)
        return _autor_para_entidade(modelo) if modelo else None

    def listar(self) -> list[Autor]:
        """Lista todos os autores."""
        modelos = self._session.scalars(select(AutorModel).order_by(AutorModel.id))
        return [_autor_para_entidade(m) for m in modelos]


class SqlAlchemyLivroRepository:
    """Implementa :class:`~biblioteca.repositories.interfaces.LivroRepository`."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def _autores(self, livro: Livro) -> list[AutorModel]:
        ids = [a.id for a in livro.autores if a.id is not None]
        if not ids:
            return []
        return list(self._session.scalars(select(AutorModel).where(AutorModel.id.in_(ids))))

    def adicionar(self, livro: Livro) -> Livro:
        """Persiste o livro e retorna-o com ``id`` preenchido."""
        modelo = LivroModel(
            titulo=livro.titulo,
            isbn=livro.isbn.valor,
            ano_publicacao=livro.ano_publicacao,
            exemplares_total=livro.exemplares_total,
            exemplares_disponiveis=livro.exemplares_disponiveis,
            autores=self._autores(livro),
        )
        self._session.add(modelo)
        self._session.flush()
        livro.id = modelo.id
        return livro

    def obter_por_id(self, livro_id: int) -> Livro | None:
        """Busca por id."""
        modelo = self._session.get(LivroModel, livro_id)
        return _livro_para_entidade(modelo) if modelo else None

    def obter_por_isbn(self, isbn: str) -> Livro | None:
        """Busca pelo ISBN normalizado."""
        modelo = self._session.scalar(select(LivroModel).where(LivroModel.isbn == isbn))
        return _livro_para_entidade(modelo) if modelo else None

    def listar(self, *, somente_disponiveis: bool = False) -> list[Livro]:
        """Lista livros, opcionalmente só os com exemplar disponível."""
        consulta = select(LivroModel).order_by(LivroModel.id)
        if somente_disponiveis:
            consulta = consulta.where(LivroModel.exemplares_disponiveis > 0)
        return [_livro_para_entidade(m) for m in self._session.scalars(consulta)]

    def atualizar(self, livro: Livro) -> Livro:
        """Atualiza os dados (inclusive estoque)."""
        modelo = self._session.get(LivroModel, livro.id) if livro.id is not None else None
        if modelo is None:
            raise RecursoNaoEncontradoError(f"Livro {livro.id} não encontrado")
        modelo.titulo = livro.titulo
        modelo.isbn = livro.isbn.valor
        modelo.ano_publicacao = livro.ano_publicacao
        modelo.exemplares_total = livro.exemplares_total
        modelo.exemplares_disponiveis = livro.exemplares_disponiveis
        modelo.autores = self._autores(livro)
        self._session.flush()
        return livro

    def remover(self, livro_id: int) -> None:
        """Remove o livro."""
        modelo = self._session.get(LivroModel, livro_id)
        if modelo is None:
            raise RecursoNaoEncontradoError(f"Livro {livro_id} não encontrado")
        self._session.delete(modelo)
        self._session.flush()
