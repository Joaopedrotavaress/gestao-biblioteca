"""Testes de unidade das entidades de domínio."""

from datetime import date
from decimal import Decimal

import pytest

from biblioteca.domain.entities import (
    Autor,
    Emprestimo,
    Livro,
    Multa,
    Reserva,
    StatusEmprestimo,
    StatusReserva,
    TipoUsuario,
    Usuario,
)
from biblioteca.domain.exceptions import (
    EmprestimoJaDevolvidoError,
    LivroIndisponivelError,
    MultaJaPagaError,
    RenovacaoNaoPermitidaError,
    ReservaInvalidaError,
    ValidacaoError,
)
from biblioteca.domain.value_objects import ISBN, Email


def _livro(total: int = 2, disponiveis: int = 2) -> Livro:
    return Livro("Dom Casmurro", ISBN("9788535914849"), 1899, total, disponiveis)


def _emprestimo() -> Emprestimo:
    return Emprestimo(
        livro_id=1,
        usuario_id=1,
        data_emprestimo=date(2026, 3, 1),
        data_prevista_devolucao=date(2026, 3, 15),
    )


class TestAutor:
    @pytest.mark.parametrize(
        ("nome", "citacao"),
        [
            ("Machado de Assis", "ASSIS, Machado de"),
            ("Clarice Lispector", "LISPECTOR, Clarice"),
            ("Platão", "PLATÃO"),
        ],
    )
    def test_nome_citacao(self, nome: str, citacao: str) -> None:
        assert Autor(nome).nome_citacao() == citacao


class TestLivro:
    def test_retirar_e_devolver_exemplar(self) -> None:
        livro = _livro(total=2, disponiveis=2)

        livro.retirar_exemplar()
        assert livro.exemplares_disponiveis == 1
        assert livro.esta_disponivel()

        livro.devolver_exemplar()
        assert livro.exemplares_disponiveis == 2

    def test_retirar_sem_estoque_levanta_erro(self) -> None:
        livro = _livro(total=1, disponiveis=0)

        assert not livro.esta_disponivel()
        with pytest.raises(LivroIndisponivelError):
            livro.retirar_exemplar()

    def test_devolver_nao_ultrapassa_o_total(self) -> None:
        livro = _livro(total=2, disponiveis=2)

        livro.devolver_exemplar()

        assert livro.exemplares_disponiveis == 2

    def test_adicionar_exemplares(self) -> None:
        livro = _livro(total=2, disponiveis=1)

        livro.adicionar_exemplares(3)

        assert (livro.exemplares_total, livro.exemplares_disponiveis) == (5, 4)

    @pytest.mark.parametrize("quantidade", [0, -1])
    def test_adicionar_quantidade_invalida(self, quantidade: int) -> None:
        with pytest.raises(ValidacaoError):
            _livro().adicionar_exemplares(quantidade)


class TestUsuario:
    def test_aluno_usa_limite_e_prazo_base(self) -> None:
        aluno = Usuario("Ana", Email("ana@exemplo.com"))

        assert aluno.limite_emprestimos(3) == 3
        assert aluno.prazo_dias(14) == 14

    def test_professor_tem_o_dobro(self) -> None:
        professor = Usuario("Carlos", Email("carlos@exemplo.com"), TipoUsuario.PROFESSOR)

        assert professor.limite_emprestimos(3) == 6
        assert professor.prazo_dias(14) == 28

    def test_desativar(self) -> None:
        usuario = Usuario("Ana", Email("ana@exemplo.com"))

        usuario.desativar()

        assert usuario.ativo is False


class TestEmprestimo:
    @pytest.mark.parametrize(
        ("hoje", "dias", "atrasado"),
        [
            (date(2026, 3, 10), 0, False),
            (date(2026, 3, 15), 0, False),  # no último dia do prazo ainda está em dia
            (date(2026, 3, 16), 1, True),
            (date(2026, 4, 14), 30, True),
        ],
    )
    def test_atraso(self, hoje: date, dias: int, atrasado: bool) -> None:
        emprestimo = _emprestimo()

        assert emprestimo.dias_atraso(hoje) == dias
        assert emprestimo.esta_atrasado(hoje) is atrasado

    def test_registrar_devolucao(self) -> None:
        emprestimo = _emprestimo()

        emprestimo.registrar_devolucao(date(2026, 3, 12))

        assert emprestimo.status is StatusEmprestimo.DEVOLVIDO
        assert emprestimo.data_devolucao == date(2026, 3, 12)
        assert not emprestimo.esta_ativo()

    def test_nao_devolve_duas_vezes(self) -> None:
        emprestimo = _emprestimo()
        emprestimo.registrar_devolucao(date(2026, 3, 12))

        with pytest.raises(EmprestimoJaDevolvidoError):
            emprestimo.registrar_devolucao(date(2026, 3, 13))

    def test_devolucao_anterior_ao_emprestimo_e_invalida(self) -> None:
        with pytest.raises(ValidacaoError):
            _emprestimo().registrar_devolucao(date(2026, 2, 28))

    def test_renovar_estende_o_prazo(self) -> None:
        emprestimo = _emprestimo()

        emprestimo.renovar(dias=14, max_renovacoes=1)

        assert emprestimo.data_prevista_devolucao == date(2026, 3, 29)
        assert emprestimo.renovacoes == 1

    def test_renovar_respeita_o_maximo(self) -> None:
        emprestimo = _emprestimo()
        emprestimo.renovar(dias=14, max_renovacoes=1)

        with pytest.raises(RenovacaoNaoPermitidaError):
            emprestimo.renovar(dias=14, max_renovacoes=1)

    def test_nao_renova_emprestimo_devolvido(self) -> None:
        emprestimo = _emprestimo()
        emprestimo.registrar_devolucao(date(2026, 3, 12))

        with pytest.raises(EmprestimoJaDevolvidoError):
            emprestimo.renovar(dias=14, max_renovacoes=1)


class TestMulta:
    def test_pagar(self) -> None:
        multa = Multa(1, 1, Decimal("6.00"), date(2026, 3, 21))
        assert not multa.esta_paga()

        multa.pagar(date(2026, 3, 22))

        assert multa.esta_paga()
        assert multa.data_pagamento == date(2026, 3, 22)

    def test_nao_paga_duas_vezes(self) -> None:
        multa = Multa(1, 1, Decimal("6.00"), date(2026, 3, 21))
        multa.pagar(date(2026, 3, 22))

        with pytest.raises(MultaJaPagaError):
            multa.pagar(date(2026, 3, 23))


class TestReserva:
    def test_atender(self) -> None:
        reserva = Reserva(1, 1, date(2026, 3, 10))
        assert reserva.esta_ativa()

        reserva.atender()

        assert reserva.status is StatusReserva.ATENDIDA
        assert not reserva.esta_ativa()

    def test_cancelar(self) -> None:
        reserva = Reserva(1, 1, date(2026, 3, 10))

        reserva.cancelar()

        assert reserva.status is StatusReserva.CANCELADA

    @pytest.mark.parametrize("operacao", ["atender", "cancelar"])
    def test_somente_reserva_ativa_muda_de_estado(self, operacao: str) -> None:
        reserva = Reserva(1, 1, date(2026, 3, 10))
        reserva.cancelar()

        with pytest.raises(ReservaInvalidaError):
            getattr(reserva, operacao)()
