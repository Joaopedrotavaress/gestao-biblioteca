"""Testes de unidade do serviço de empréstimos (regras de negócio principais)."""

from collections.abc import Callable
from datetime import timedelta
from decimal import Decimal
from types import SimpleNamespace

import pytest

from biblioteca.domain.entities import Livro, StatusEmprestimo, TipoUsuario, Usuario
from biblioteca.domain.exceptions import (
    EmprestimoJaDevolvidoError,
    LimiteEmprestimosExcedidoError,
    LivroIndisponivelError,
    RecursoNaoEncontradoError,
    RenovacaoNaoPermitidaError,
    UsuarioComPendenciaError,
)
from biblioteca.services.emprestimo_service import EmprestimoService
from biblioteca.services.multa_service import MultaService
from biblioteca.services.reserva_service import ReservaService
from biblioteca.services.usuario_service import UsuarioService
from tests.conftest import HOJE
from tests.support import RelogioFixo

LivroFactory = Callable[..., Livro]
UsuarioFactory = Callable[..., Usuario]


class TestEmprestar:
    def test_registra_emprestimo_com_prazo_de_14_dias_e_baixa_o_estoque(
        self,
        emprestimo_service: EmprestimoService,
        repos: SimpleNamespace,
        livro_factory: LivroFactory,
        usuario_factory: UsuarioFactory,
    ) -> None:
        livro, usuario = livro_factory(exemplares=2), usuario_factory()

        emprestimo = emprestimo_service.emprestar(usuario.id, livro.id)

        assert emprestimo.id is not None
        assert emprestimo.status is StatusEmprestimo.ATIVO
        assert emprestimo.data_emprestimo == HOJE
        assert emprestimo.data_prevista_devolucao == HOJE + timedelta(days=14)
        assert repos.livros.obter_por_id(livro.id).exemplares_disponiveis == 1
        assert emprestimo_service.listar_ativos(usuario.id) == [emprestimo]

    def test_professor_tem_prazo_em_dobro(
        self,
        emprestimo_service: EmprestimoService,
        livro_factory: LivroFactory,
        usuario_factory: UsuarioFactory,
    ) -> None:
        professor = usuario_factory(tipo=TipoUsuario.PROFESSOR)

        emprestimo = emprestimo_service.emprestar(professor.id, livro_factory().id)

        assert emprestimo.data_prevista_devolucao == HOJE + timedelta(days=28)

    def test_livro_sem_exemplar_disponivel(
        self,
        emprestimo_service: EmprestimoService,
        livro_factory: LivroFactory,
        usuario_factory: UsuarioFactory,
    ) -> None:
        livro = livro_factory(exemplares=1)
        emprestimo_service.emprestar(usuario_factory().id, livro.id)

        with pytest.raises(LivroIndisponivelError):
            emprestimo_service.emprestar(usuario_factory().id, livro.id)

    @pytest.mark.parametrize(
        ("tipo", "limite"), [(TipoUsuario.ALUNO, 3), (TipoUsuario.PROFESSOR, 6)]
    )
    def test_limite_de_emprestimos_simultaneos(
        self,
        emprestimo_service: EmprestimoService,
        livro_factory: LivroFactory,
        usuario_factory: UsuarioFactory,
        tipo: TipoUsuario,
        limite: int,
    ) -> None:
        usuario = usuario_factory(tipo=tipo)
        for _ in range(limite):
            emprestimo_service.emprestar(usuario.id, livro_factory().id)

        with pytest.raises(LimiteEmprestimosExcedidoError):
            emprestimo_service.emprestar(usuario.id, livro_factory().id)

    def test_devolver_libera_vaga_no_limite(
        self,
        emprestimo_service: EmprestimoService,
        livro_factory: LivroFactory,
        usuario_factory: UsuarioFactory,
    ) -> None:
        usuario = usuario_factory()
        emprestimos = [emprestimo_service.emprestar(usuario.id, livro_factory().id) for _ in "123"]

        emprestimo_service.devolver(emprestimos[0].id)

        assert emprestimo_service.emprestar(usuario.id, livro_factory().id).id is not None

    def test_usuario_inativo(
        self,
        emprestimo_service: EmprestimoService,
        usuario_service: UsuarioService,
        livro_factory: LivroFactory,
        usuario_factory: UsuarioFactory,
    ) -> None:
        usuario = usuario_factory()
        usuario_service.desativar(usuario.id)

        with pytest.raises(UsuarioComPendenciaError):
            emprestimo_service.emprestar(usuario.id, livro_factory().id)

    def test_usuario_e_livro_inexistentes(
        self,
        emprestimo_service: EmprestimoService,
        livro_factory: LivroFactory,
        usuario_factory: UsuarioFactory,
    ) -> None:
        with pytest.raises(RecursoNaoEncontradoError):
            emprestimo_service.emprestar(999, livro_factory().id)
        with pytest.raises(RecursoNaoEncontradoError):
            emprestimo_service.emprestar(usuario_factory().id, 999)
        with pytest.raises(RecursoNaoEncontradoError):
            emprestimo_service.listar_ativos(999)

    def test_regra_violada_nao_altera_o_estoque(
        self,
        emprestimo_service: EmprestimoService,
        usuario_service: UsuarioService,
        repos: SimpleNamespace,
        livro_factory: LivroFactory,
        usuario_factory: UsuarioFactory,
    ) -> None:
        livro, usuario = livro_factory(), usuario_factory()
        usuario_service.desativar(usuario.id)

        with pytest.raises(UsuarioComPendenciaError):
            emprestimo_service.emprestar(usuario.id, livro.id)

        assert repos.livros.obter_por_id(livro.id).exemplares_disponiveis == 1


class TestDevolver:
    def test_devolucao_em_dia_nao_gera_multa(
        self,
        emprestimo_service: EmprestimoService,
        multa_service: MultaService,
        repos: SimpleNamespace,
        relogio: RelogioFixo,
        livro_factory: LivroFactory,
        usuario_factory: UsuarioFactory,
    ) -> None:
        livro, usuario = livro_factory(), usuario_factory()
        emprestimo = emprestimo_service.emprestar(usuario.id, livro.id)
        relogio.avancar(14)  # último dia do prazo

        devolvido = emprestimo_service.devolver(emprestimo.id)

        assert devolvido.status is StatusEmprestimo.DEVOLVIDO
        assert devolvido.data_devolucao == relogio.hoje
        assert repos.livros.obter_por_id(livro.id).exemplares_disponiveis == 1
        assert multa_service.listar_do_usuario(usuario.id) == []
        assert emprestimo_service.listar_ativos(usuario.id) == []

    def test_devolucao_com_20_dias_gera_multa_de_6_reais(
        self,
        emprestimo_service: EmprestimoService,
        multa_service: MultaService,
        relogio: RelogioFixo,
        livro_factory: LivroFactory,
        usuario_factory: UsuarioFactory,
    ) -> None:
        usuario = usuario_factory()
        emprestimo = emprestimo_service.emprestar(usuario.id, livro_factory().id)
        relogio.avancar(20)

        emprestimo_service.devolver(emprestimo.id)

        (multa,) = multa_service.listar_do_usuario(usuario.id)
        assert multa.valor == Decimal("6.00")
        assert multa.emprestimo_id == emprestimo.id
        assert multa.data_geracao == relogio.hoje

    def test_multa_pendente_bloqueia_ate_o_pagamento(
        self,
        emprestimo_service: EmprestimoService,
        multa_service: MultaService,
        relogio: RelogioFixo,
        livro_factory: LivroFactory,
        usuario_factory: UsuarioFactory,
    ) -> None:
        usuario = usuario_factory()
        emprestimo = emprestimo_service.emprestar(usuario.id, livro_factory().id)
        relogio.avancar(20)
        emprestimo_service.devolver(emprestimo.id)

        with pytest.raises(UsuarioComPendenciaError):
            emprestimo_service.emprestar(usuario.id, livro_factory().id)

        (multa,) = multa_service.listar_do_usuario(usuario.id)
        multa_service.pagar(multa.id)
        assert emprestimo_service.emprestar(usuario.id, livro_factory().id).id is not None

    def test_nao_devolve_duas_vezes_nem_emprestimo_inexistente(
        self,
        emprestimo_service: EmprestimoService,
        livro_factory: LivroFactory,
        usuario_factory: UsuarioFactory,
    ) -> None:
        emprestimo = emprestimo_service.emprestar(usuario_factory().id, livro_factory().id)
        emprestimo_service.devolver(emprestimo.id)

        with pytest.raises(EmprestimoJaDevolvidoError):
            emprestimo_service.devolver(emprestimo.id)
        with pytest.raises(RecursoNaoEncontradoError):
            emprestimo_service.devolver(999)


class TestRenovar:
    def test_renova_por_mais_um_prazo(
        self,
        emprestimo_service: EmprestimoService,
        repos: SimpleNamespace,
        livro_factory: LivroFactory,
        usuario_factory: UsuarioFactory,
    ) -> None:
        emprestimo = emprestimo_service.emprestar(usuario_factory().id, livro_factory().id)

        renovado = emprestimo_service.renovar(emprestimo.id)

        assert renovado.renovacoes == 1
        assert renovado.data_prevista_devolucao == HOJE + timedelta(days=28)
        assert repos.emprestimos.obter_por_id(emprestimo.id).renovacoes == 1

    def test_nao_renova_alem_do_maximo(
        self,
        emprestimo_service: EmprestimoService,
        livro_factory: LivroFactory,
        usuario_factory: UsuarioFactory,
    ) -> None:
        emprestimo = emprestimo_service.emprestar(usuario_factory().id, livro_factory().id)
        emprestimo_service.renovar(emprestimo.id)

        with pytest.raises(RenovacaoNaoPermitidaError):
            emprestimo_service.renovar(emprestimo.id)

    def test_nao_renova_atrasado(
        self,
        emprestimo_service: EmprestimoService,
        relogio: RelogioFixo,
        livro_factory: LivroFactory,
        usuario_factory: UsuarioFactory,
    ) -> None:
        emprestimo = emprestimo_service.emprestar(usuario_factory().id, livro_factory().id)
        relogio.avancar(15)

        with pytest.raises(RenovacaoNaoPermitidaError):
            emprestimo_service.renovar(emprestimo.id)

    def test_nao_renova_com_fila_de_reservas(
        self,
        emprestimo_service: EmprestimoService,
        reserva_service: ReservaService,
        livro_factory: LivroFactory,
        usuario_factory: UsuarioFactory,
    ) -> None:
        livro = livro_factory(exemplares=1)
        emprestimo = emprestimo_service.emprestar(usuario_factory().id, livro.id)
        reserva_service.reservar(usuario_factory().id, livro.id)

        with pytest.raises(RenovacaoNaoPermitidaError):
            emprestimo_service.renovar(emprestimo.id)

    def test_nao_renova_devolvido_nem_inexistente(
        self,
        emprestimo_service: EmprestimoService,
        livro_factory: LivroFactory,
        usuario_factory: UsuarioFactory,
    ) -> None:
        emprestimo = emprestimo_service.emprestar(usuario_factory().id, livro_factory().id)
        emprestimo_service.devolver(emprestimo.id)

        with pytest.raises(EmprestimoJaDevolvidoError):
            emprestimo_service.renovar(emprestimo.id)
        with pytest.raises(RecursoNaoEncontradoError):
            emprestimo_service.renovar(999)
