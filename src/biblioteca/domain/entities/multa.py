"""Entidade Multa por atraso na devolução."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(slots=True)
class Multa:
    """Multa gerada na devolução de um empréstimo atrasado."""

    emprestimo_id: int
    usuario_id: int
    valor: Decimal
    data_geracao: date
    data_pagamento: date | None = None
    id: int | None = None

    def esta_paga(self) -> bool:
        """``True`` se já foi quitada."""
        # TODO(#13)
        raise NotImplementedError

    def pagar(self, data: date) -> None:
        """Registra o pagamento; levanta ``RegraDeNegocioError`` se já paga."""
        # TODO(#13)
        raise NotImplementedError
