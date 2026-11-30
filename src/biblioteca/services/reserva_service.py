"""Casos de uso da fila de reservas."""

from datetime import date

from biblioteca.domain.entities import Reserva
from biblioteca.domain.politicas import Relogio
from biblioteca.repositories.interfaces import (
    LivroRepository,
    ReservaRepository,
    UsuarioRepository,
)


class ReservaService:
    """Gerencia a fila FIFO de reservas por livro.

    Regras: só é possível reservar livro **sem** exemplar disponível; um
    usuário não pode ter duas reservas ativas para o mesmo livro.
    """

    def __init__(
        self,
        reservas: ReservaRepository,
        livros: LivroRepository,
        usuarios: UsuarioRepository,
        relogio: Relogio = date.today,
    ) -> None:
        self._reservas = reservas
        self._livros = livros
        self._usuarios = usuarios
        self._relogio = relogio

    def reservar(self, usuario_id: int, livro_id: int) -> Reserva:
        """Entra na fila do livro (``ReservaInvalidaError`` se violar as regras)."""
        # TODO(#13)
        raise NotImplementedError

    def cancelar(self, reserva_id: int) -> Reserva:
        """Cancela uma reserva ativa."""
        # TODO(#13)
        raise NotImplementedError

    def proxima_da_fila(self, livro_id: int) -> Reserva | None:
        """Primeira reserva ativa do livro, ou ``None``."""
        # TODO(#13)
        raise NotImplementedError

    def pode_emprestar(self, usuario_id: int, livro_id: int) -> bool:
        """``True`` se não há fila ou se o usuário é o primeiro dela."""
        # TODO(#13)
        raise NotImplementedError

    def atender(self, usuario_id: int, livro_id: int) -> None:
        """Marca a reserva do usuário como atendida quando ele efetiva o empréstimo."""
        # TODO(#13)
        raise NotImplementedError
