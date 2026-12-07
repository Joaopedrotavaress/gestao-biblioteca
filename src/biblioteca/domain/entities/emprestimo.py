"""Entidade Empréstimo."""

from dataclasses import dataclass
from datetime import date, timedelta
from enum import StrEnum

from biblioteca.domain.exceptions import (
    EmprestimoJaDevolvidoError,
    RenovacaoNaoPermitidaError,
    ValidacaoError,
)


class StatusEmprestimo(StrEnum):
    """Situação do empréstimo."""

    ATIVO = "ativo"
    DEVOLVIDO = "devolvido"


@dataclass(slots=True)
class Emprestimo:
    """Empréstimo de um exemplar de livro a um usuário."""

    livro_id: int
    usuario_id: int
    data_emprestimo: date
    data_prevista_devolucao: date
    data_devolucao: date | None = None
    renovacoes: int = 0
    status: StatusEmprestimo = StatusEmprestimo.ATIVO
    id: int | None = None

    def esta_ativo(self) -> bool:
        """``True`` se o exemplar ainda não foi devolvido."""
        return self.status is StatusEmprestimo.ATIVO

    def esta_atrasado(self, hoje: date) -> bool:
        """``True`` se a data de referência é posterior à data prevista de devolução."""
        return self.dias_atraso(hoje) > 0

    def dias_atraso(self, hoje: date) -> int:
        """Dias de atraso na data de referência (0 se em dia)."""
        return max(0, (hoje - self.data_prevista_devolucao).days)

    def registrar_devolucao(self, data: date) -> None:
        """Encerra o empréstimo; levanta ``EmprestimoJaDevolvidoError`` se já encerrado."""
        if not self.esta_ativo():
            raise EmprestimoJaDevolvidoError("Empréstimo já foi devolvido")
        if data < self.data_emprestimo:
            raise ValidacaoError("Data de devolução anterior à data do empréstimo")
        self.data_devolucao = data
        self.status = StatusEmprestimo.DEVOLVIDO

    def renovar(self, dias: int, max_renovacoes: int) -> None:
        """Estende a data prevista, respeitando o máximo de renovações."""
        if not self.esta_ativo():
            raise EmprestimoJaDevolvidoError("Empréstimo já foi devolvido")
        if self.renovacoes >= max_renovacoes:
            raise RenovacaoNaoPermitidaError("Número máximo de renovações atingido")
        self.data_prevista_devolucao += timedelta(days=dias)
        self.renovacoes += 1
