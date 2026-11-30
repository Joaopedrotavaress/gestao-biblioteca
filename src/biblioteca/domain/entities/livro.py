"""Entidade Livro (um título com N exemplares físicos)."""

from dataclasses import dataclass, field

from biblioteca.domain.entities.autor import Autor
from biblioteca.domain.value_objects import ISBN


@dataclass(slots=True)
class Livro:
    """Livro do acervo e seu controle de estoque de exemplares."""

    titulo: str
    isbn: ISBN
    ano_publicacao: int
    exemplares_total: int = 1
    exemplares_disponiveis: int = 1
    autores: list[Autor] = field(default_factory=list)
    id: int | None = None

    def esta_disponivel(self) -> bool:
        """``True`` se houver pelo menos um exemplar disponível."""
        # TODO(#11)
        raise NotImplementedError

    def retirar_exemplar(self) -> None:
        """Decrementa os disponíveis; levanta ``LivroIndisponivelError`` se zero."""
        # TODO(#11)
        raise NotImplementedError

    def devolver_exemplar(self) -> None:
        """Incrementa os disponíveis sem ultrapassar ``exemplares_total``."""
        # TODO(#11)
        raise NotImplementedError
