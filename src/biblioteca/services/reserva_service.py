"""Casos de uso da fila de reservas."""

from datetime import date

from biblioteca.domain.entities import Reserva
from biblioteca.domain.exceptions import (
    RecursoNaoEncontradoError,
    ReservaInvalidaError,
    UsuarioComPendenciaError,
)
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
        usuario = self._usuarios.obter_por_id(usuario_id)
        if usuario is None:
            raise RecursoNaoEncontradoError(f"Usuário {usuario_id} não encontrado")
        if not usuario.ativo:
            raise UsuarioComPendenciaError("Usuário inativo não pode fazer reservas")
        livro = self._livros.obter_por_id(livro_id)
        if livro is None:
            raise RecursoNaoEncontradoError(f"Livro {livro_id} não encontrado")
        if livro.esta_disponivel():
            raise ReservaInvalidaError(
                "O livro tem exemplar disponível: faça o empréstimo em vez da reserva"
            )
        if any(r.usuario_id == usuario_id for r in self.fila(livro_id)):
            raise ReservaInvalidaError("O usuário já tem uma reserva ativa para este livro")
        reserva = Reserva(livro_id=livro_id, usuario_id=usuario_id, data_reserva=self._relogio())
        return self._reservas.adicionar(reserva)

    def cancelar(self, reserva_id: int) -> Reserva:
        """Cancela uma reserva ativa."""
        reserva = self._reservas.obter_por_id(reserva_id)
        if reserva is None:
            raise RecursoNaoEncontradoError(f"Reserva {reserva_id} não encontrada")
        reserva.cancelar()
        return self._reservas.atualizar(reserva)

    def fila(self, livro_id: int) -> list[Reserva]:
        """Reservas ativas do livro em ordem de chegada."""
        return self._reservas.listar_ativas_por_livro(livro_id)

    def proxima_da_fila(self, livro_id: int) -> Reserva | None:
        """Primeira reserva ativa do livro, ou ``None``."""
        fila = self.fila(livro_id)
        return fila[0] if fila else None

    def pode_emprestar(self, usuario_id: int, livro_id: int) -> bool:
        """``True`` se não há fila ou se o usuário é o primeiro dela."""
        proxima = self.proxima_da_fila(livro_id)
        return proxima is None or proxima.usuario_id == usuario_id

    def atender(self, usuario_id: int, livro_id: int) -> None:
        """Marca a reserva do usuário como atendida quando ele efetiva o empréstimo."""
        for reserva in self.fila(livro_id):
            if reserva.usuario_id == usuario_id:
                reserva.atender()
                self._reservas.atualizar(reserva)
                return
