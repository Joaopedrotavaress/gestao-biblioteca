"""Entidade Livro (um título com N exemplares físicos)."""

from dataclasses import dataclass, field

from biblioteca.domain.entities.autor import Autor
from biblioteca.domain.exceptions import LivroIndisponivelError, ValidacaoError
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
        return self.exemplares_disponiveis > 0

    def retirar_exemplar(self) -> None:
        """Decrementa os disponíveis; levanta ``LivroIndisponivelError`` se zero."""
        if not self.esta_disponivel():
            raise LivroIndisponivelError(f"Não há exemplares disponíveis de {self.titulo!r}")
        self.exemplares_disponiveis -= 1

    def devolver_exemplar(self) -> None:
        """Incrementa os disponíveis sem ultrapassar ``exemplares_total``."""
        if self.exemplares_disponiveis < self.exemplares_total:
            self.exemplares_disponiveis += 1

    def adicionar_exemplares(self, quantidade: int) -> None:
        """Aumenta o total e o disponível (``quantidade >= 1``)."""
        if quantidade < 1:
            raise ValidacaoError("A quantidade de exemplares deve ser pelo menos 1")
        self.exemplares_total += quantidade
        self.exemplares_disponiveis += quantidade
