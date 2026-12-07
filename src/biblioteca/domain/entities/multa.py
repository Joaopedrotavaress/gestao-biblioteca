"""Entidade Multa por atraso na devolução."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from biblioteca.domain.exceptions import MultaJaPagaError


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
        return self.data_pagamento is not None

    def pagar(self, data: date) -> None:
        """Registra o pagamento; levanta ``MultaJaPagaError`` se já paga."""
        if self.esta_paga():
            raise MultaJaPagaError("Multa já foi paga")
        self.data_pagamento = data
