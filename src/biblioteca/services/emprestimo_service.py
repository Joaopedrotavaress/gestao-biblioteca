"""Casos de uso de empréstimo, devolução e renovação."""

from datetime import date

from biblioteca.domain.entities import Emprestimo
from biblioteca.domain.politicas import PoliticaBiblioteca, Relogio
from biblioteca.repositories.interfaces import (
    EmprestimoRepository,
    LivroRepository,
    UsuarioRepository,
)
from biblioteca.services.multa_service import MultaService
from biblioteca.services.reserva_service import ReservaService


class EmprestimoService:
    """Orquestra as regras de empréstimo.

    Regras (ver ``docs/casos-de-uso.md``, issue #14):

    1. usuário deve existir e estar ativo;
    2. usuário não pode ter multa pendente (``UsuarioComPendenciaError``);
    3. respeitar o limite de empréstimos simultâneos (``LimiteEmprestimosExcedidoError``);
    4. livro deve ter exemplar disponível (``LivroIndisponivelError``);
    5. se houver fila de reserva, só o primeiro da fila pode pegar o livro;
    6. data prevista = hoje + prazo do tipo de usuário.
    """

    def __init__(
        self,
        livros: LivroRepository,
        usuarios: UsuarioRepository,
        emprestimos: EmprestimoRepository,
        multas: MultaService,
        reservas: ReservaService,
        politica: PoliticaBiblioteca,
        relogio: Relogio = date.today,
    ) -> None:
        self._livros = livros
        self._usuarios = usuarios
        self._emprestimos = emprestimos
        self._multas = multas
        self._reservas = reservas
        self._politica = politica
        self._relogio = relogio

    def emprestar(self, usuario_id: int, livro_id: int) -> Emprestimo:
        """Registra um novo empréstimo aplicando todas as regras acima."""
        # TODO(#12)
        raise NotImplementedError

    def devolver(self, emprestimo_id: int) -> Emprestimo:
        """Registra a devolução.

        Devolve o exemplar ao estoque, gera multa se houver atraso
        (``MultaService``) e notifica a fila de reservas (``ReservaService``).
        """
        # TODO(#12)
        raise NotImplementedError

    def renovar(self, emprestimo_id: int) -> Emprestimo:
        """Renova o prazo se: não atrasado, sem reservas na fila, abaixo do máximo de renovações."""
        # TODO(#12)
        raise NotImplementedError

    def listar_ativos(self, usuario_id: int) -> list[Emprestimo]:
        """Empréstimos ativos do usuário."""
        # TODO(#12)
        raise NotImplementedError
