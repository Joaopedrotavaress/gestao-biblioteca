"""Entidade Empréstimo."""

from dataclasses import dataclass
from datetime import date
from enum import StrEnum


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

    def esta_atrasado(self, hoje: date) -> bool:
        """``True`` se a data de referência é posterior à data prevista de devolução."""
        # TODO(#11)
        raise NotImplementedError

    def dias_atraso(self, hoje: date) -> int:
        """Dias de atraso na data de referência (0 se em dia)."""
        # TODO(#11)
        raise NotImplementedError

    def registrar_devolucao(self, data: date) -> None:
        """Encerra o empréstimo; levanta ``EmprestimoJaDevolvidoError`` se já encerrado."""
        # TODO(#11)
        raise NotImplementedError

    def renovar(self, dias: int, max_renovacoes: int) -> None:
        """Estende a data prevista, respeitando o máximo de renovações."""
        # TODO(#11)
        raise NotImplementedError
