"""Testes de unidade dos serviços de multas e de reservas (fila FIFO)."""

from collections.abc import Callable
from datetime import date
from decimal import Decimal

import pytest

from biblioteca.domain.entities import Emprestimo, Livro, StatusReserva, Usuario
from biblioteca.domain.exceptions import (
    LivroIndisponivelError,
    MultaJaPagaError,
    RecursoNaoEncontradoError,
    ReservaInvalidaError,
    UsuarioComPendenciaError,
)
from biblioteca.domain.politicas import PoliticaBiblioteca
from biblioteca.services.emprestimo_service import EmprestimoService
from biblioteca.services.multa_service import MultaService
from biblioteca.services.reserva_service import ReservaService
from biblioteca.services.usuario_service import UsuarioService
from tests.support import MultaRepositoryFake, RelogioFixo

LivroFactory = Callable[..., Livro]
UsuarioFactory = Callable[..., Usuario]


class TestMultaService:
    @pytest.mark.parametrize(
        ("dias", "valor"),
        [
            (-3, "0.00"),
            (0, "0.00"),
            (1, "1.00"),
            (6, "6.00"),
            (50, "50.00"),  # exatamente o teto
            (51, "50.00"),  # limitado ao teto
            (365, "50.00"),
        ],
    )
    def test_calcula_valor_com_teto(
        self, multa_service: MultaService, dias: int, valor: str
    ) -> None:
        assert multa_service.calcular_valor(dias) == Decimal(valor)

    def test_politica_configuravel(self, relogio: RelogioFixo) -> None:
        politica = PoliticaBiblioteca(multa_diaria=Decimal("0.75"), multa_maxima=Decimal("10"))
        service = MultaService(MultaRepositoryFake(), politica, relogio)

        assert service.calcular_valor(3) == Decimal("2.25")
        assert service.calcular_valor(100) == Decimal("10.00")

    def test_nao_gera_multa_para_emprestimo_ativo_ou_em_dia(
        self, multa_service: MultaService
    ) -> None:
        ativo = Emprestimo(1, 1, date(2026, 3, 1), date(2026, 3, 15), id=1)
        em_dia = Emprestimo(1, 1, date(2026, 3, 1), date(2026, 3, 15), date(2026, 3, 15), id=2)

        assert multa_service.gerar_para_emprestimo(ativo) is None
        assert multa_service.gerar_para_emprestimo(em_dia) is None
        assert not multa_service.possui_pendencias(1)

    def test_gera_paga_e_consulta_pendencias(
        self, multa_service: MultaService, relogio: RelogioFixo
    ) -> None:
        atrasado = Emprestimo(1, 7, date(2026, 3, 1), date(2026, 3, 15), date(2026, 3, 18), id=1)

        multa = multa_service.gerar_para_emprestimo(atrasado)

        assert multa is not None
        assert multa.valor == Decimal("3.00")
        assert multa_service.possui_pendencias(7)

        paga = multa_service.pagar(multa.id)

        assert paga.data_pagamento == relogio.hoje
        assert not multa_service.possui_pendencias(7)
        assert multa_service.listar_do_usuario(7) == [paga]

    def test_pagar_inexistente_ou_ja_paga(self, multa_service: MultaService) -> None:
        atrasado = Emprestimo(1, 7, date(2026, 3, 1), date(2026, 3, 15), date(2026, 3, 18), id=1)
        multa = multa_service.gerar_para_emprestimo(atrasado)
        assert multa is not None
        multa_service.pagar(multa.id)

        with pytest.raises(MultaJaPagaError):
            multa_service.pagar(multa.id)
        with pytest.raises(RecursoNaoEncontradoError):
            multa_service.pagar(999)


class TestReservaService:
    def test_nao_reserva_livro_disponivel(
        self,
        reserva_service: ReservaService,
        livro_factory: LivroFactory,
        usuario_factory: UsuarioFactory,
    ) -> None:
        with pytest.raises(ReservaInvalidaError):
            reserva_service.reservar(usuario_factory().id, livro_factory().id)

    def test_fila_fifo_da_prioridade_ao_primeiro(
        self,
        reserva_service: ReservaService,
        emprestimo_service: EmprestimoService,
        livro_factory: LivroFactory,
        usuario_factory: UsuarioFactory,
    ) -> None:
        livro = livro_factory(exemplares=1)
        ana, bia, caio = usuario_factory("Ana"), usuario_factory("Bia"), usuario_factory("Caio")
        emprestimo = emprestimo_service.emprestar(ana.id, livro.id)
        reserva_bia = reserva_service.reservar(bia.id, livro.id)
        reserva_service.reservar(caio.id, livro.id)
        emprestimo_service.devolver(emprestimo.id)

        assert reserva_service.proxima_da_fila(livro.id) == reserva_bia
        assert reserva_service.pode_emprestar(bia.id, livro.id)
        assert not reserva_service.pode_emprestar(caio.id, livro.id)
        with pytest.raises(LivroIndisponivelError):
            emprestimo_service.emprestar(caio.id, livro.id)

        emprestimo_service.emprestar(bia.id, livro.id)

        assert [r.usuario_id for r in reserva_service.fila(livro.id)] == [caio.id]

    def test_emprestimo_atende_a_reserva(
        self,
        reserva_service: ReservaService,
        emprestimo_service: EmprestimoService,
        repos: object,
        livro_factory: LivroFactory,
        usuario_factory: UsuarioFactory,
    ) -> None:
        livro = livro_factory(exemplares=1)
        emprestimo = emprestimo_service.emprestar(usuario_factory().id, livro.id)
        bia = usuario_factory("Bia")
        reserva = reserva_service.reservar(bia.id, livro.id)
        emprestimo_service.devolver(emprestimo.id)

        emprestimo_service.emprestar(bia.id, livro.id)

        assert repos.reservas.obter_por_id(reserva.id).status is StatusReserva.ATENDIDA  # type: ignore[attr-defined]
        assert reserva_service.proxima_da_fila(livro.id) is None

    def test_nao_permite_reserva_duplicada(
        self,
        reserva_service: ReservaService,
        emprestimo_service: EmprestimoService,
        livro_factory: LivroFactory,
        usuario_factory: UsuarioFactory,
    ) -> None:
        livro = livro_factory(exemplares=1)
        emprestimo_service.emprestar(usuario_factory().id, livro.id)
        bia = usuario_factory("Bia")
        reserva_service.reservar(bia.id, livro.id)

        with pytest.raises(ReservaInvalidaError):
            reserva_service.reservar(bia.id, livro.id)

    def test_cancelar_tira_da_fila(
        self,
        reserva_service: ReservaService,
        emprestimo_service: EmprestimoService,
        livro_factory: LivroFactory,
        usuario_factory: UsuarioFactory,
    ) -> None:
        livro = livro_factory(exemplares=1)
        emprestimo_service.emprestar(usuario_factory().id, livro.id)
        bia, caio = usuario_factory("Bia"), usuario_factory("Caio")
        reserva_bia = reserva_service.reservar(bia.id, livro.id)
        reserva_service.reservar(caio.id, livro.id)

        cancelada = reserva_service.cancelar(reserva_bia.id)

        assert cancelada.status is StatusReserva.CANCELADA
        assert [r.usuario_id for r in reserva_service.fila(livro.id)] == [caio.id]
        with pytest.raises(ReservaInvalidaError):
            reserva_service.cancelar(reserva_bia.id)

    def test_recursos_inexistentes_e_usuario_inativo(
        self,
        reserva_service: ReservaService,
        usuario_service: UsuarioService,
        emprestimo_service: EmprestimoService,
        livro_factory: LivroFactory,
        usuario_factory: UsuarioFactory,
    ) -> None:
        livro = livro_factory(exemplares=1)
        emprestimo_service.emprestar(usuario_factory().id, livro.id)
        inativo = usuario_factory("Inativo")
        usuario_service.desativar(inativo.id)

        with pytest.raises(RecursoNaoEncontradoError):
            reserva_service.reservar(999, livro.id)
        with pytest.raises(RecursoNaoEncontradoError):
            reserva_service.reservar(usuario_factory().id, 999)
        with pytest.raises(RecursoNaoEncontradoError):
            reserva_service.cancelar(999)
        with pytest.raises(UsuarioComPendenciaError):
            reserva_service.reservar(inativo.id, livro.id)

    def test_atender_sem_reserva_nao_faz_nada(
        self, reserva_service: ReservaService, livro_factory: LivroFactory
    ) -> None:
        reserva_service.atender(usuario_id=1, livro_id=livro_factory().id)
