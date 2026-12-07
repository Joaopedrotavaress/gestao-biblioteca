"""Casos de uso de empréstimo, devolução e renovação."""

from datetime import date, timedelta

from biblioteca.domain.entities import Emprestimo, Usuario
from biblioteca.domain.exceptions import (
    LimiteEmprestimosExcedidoError,
    LivroIndisponivelError,
    RecursoNaoEncontradoError,
    RenovacaoNaoPermitidaError,
    UsuarioComPendenciaError,
)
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

    Regras (ver ``docs/casos-de-uso.md``):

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

    def _obter_usuario(self, usuario_id: int) -> Usuario:
        usuario = self._usuarios.obter_por_id(usuario_id)
        if usuario is None:
            raise RecursoNaoEncontradoError(f"Usuário {usuario_id} não encontrado")
        return usuario

    def _obter_emprestimo(self, emprestimo_id: int) -> Emprestimo:
        emprestimo = self._emprestimos.obter_por_id(emprestimo_id)
        if emprestimo is None:
            raise RecursoNaoEncontradoError(f"Empréstimo {emprestimo_id} não encontrado")
        return emprestimo

    def emprestar(self, usuario_id: int, livro_id: int) -> Emprestimo:
        """Registra um novo empréstimo aplicando todas as regras acima."""
        usuario = self._obter_usuario(usuario_id)
        if not usuario.ativo:
            raise UsuarioComPendenciaError("Usuário inativo não pode pegar livros emprestados")
        if self._multas.possui_pendencias(usuario_id):
            raise UsuarioComPendenciaError("Usuário possui multa pendente")

        limite = usuario.limite_emprestimos(self._politica.limite_emprestimos_por_usuario)
        if self._emprestimos.contar_ativos_por_usuario(usuario_id) >= limite:
            raise LimiteEmprestimosExcedidoError(
                f"Limite de {limite} empréstimos simultâneos atingido"
            )

        livro = self._livros.obter_por_id(livro_id)
        if livro is None:
            raise RecursoNaoEncontradoError(f"Livro {livro_id} não encontrado")
        if not livro.esta_disponivel():
            raise LivroIndisponivelError(f"Não há exemplares disponíveis de {livro.titulo!r}")
        if not self._reservas.pode_emprestar(usuario_id, livro_id):
            raise LivroIndisponivelError(
                "O exemplar está reservado para o primeiro usuário da fila de reservas"
            )

        hoje = self._relogio()
        livro.retirar_exemplar()
        self._livros.atualizar(livro)
        emprestimo = self._emprestimos.adicionar(
            Emprestimo(
                livro_id=livro_id,
                usuario_id=usuario_id,
                data_emprestimo=hoje,
                data_prevista_devolucao=hoje
                + timedelta(days=usuario.prazo_dias(self._politica.prazo_emprestimo_dias)),
            )
        )
        self._reservas.atender(usuario_id, livro_id)
        return emprestimo

    def devolver(self, emprestimo_id: int) -> Emprestimo:
        """Registra a devolução.

        Devolve o exemplar ao estoque e gera multa se houver atraso
        (``MultaService``). O exemplar devolvido fica reservado ao primeiro da
        fila de reservas (regra 5 de :meth:`emprestar`).
        """
        emprestimo = self._obter_emprestimo(emprestimo_id)
        emprestimo.registrar_devolucao(self._relogio())
        self._emprestimos.atualizar(emprestimo)

        livro = self._livros.obter_por_id(emprestimo.livro_id)
        if livro is not None:
            livro.devolver_exemplar()
            self._livros.atualizar(livro)

        self._multas.gerar_para_emprestimo(emprestimo)
        return emprestimo

    def renovar(self, emprestimo_id: int) -> Emprestimo:
        """Renova o prazo se: não atrasado, sem reservas na fila, abaixo do máximo de renovações."""
        emprestimo = self._obter_emprestimo(emprestimo_id)
        if emprestimo.esta_ativo():
            if emprestimo.esta_atrasado(self._relogio()):
                raise RenovacaoNaoPermitidaError("Empréstimo atrasado não pode ser renovado")
            if self._reservas.proxima_da_fila(emprestimo.livro_id) is not None:
                raise RenovacaoNaoPermitidaError("Há reservas na fila para este livro")
        usuario = self._obter_usuario(emprestimo.usuario_id)
        emprestimo.renovar(
            dias=usuario.prazo_dias(self._politica.prazo_emprestimo_dias),
            max_renovacoes=self._politica.max_renovacoes,
        )
        return self._emprestimos.atualizar(emprestimo)

    def listar_ativos(self, usuario_id: int) -> list[Emprestimo]:
        """Empréstimos ativos do usuário (``RecursoNaoEncontradoError`` se ele não existir)."""
        self._obter_usuario(usuario_id)
        return self._emprestimos.listar_ativos_por_usuario(usuario_id)
