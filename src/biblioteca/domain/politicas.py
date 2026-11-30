"""Parâmetros das regras de negócio, injetados nos serviços.

Separar a política das entidades permite que os testes usem valores
controlados e que a configuração (``Settings``) altere as regras sem mudar
código (princípio Aberto/Fechado).
"""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

#: Fonte de "hoje" injetável. Nos testes: ``relogio = lambda: date(2026, 1, 10)``.
type Relogio = Callable[[], date]


@dataclass(frozen=True, slots=True)
class PoliticaBiblioteca:
    """Regras parametrizáveis de empréstimo e multa."""

    prazo_emprestimo_dias: int = 14
    limite_emprestimos_por_usuario: int = 3
    multa_diaria: Decimal = Decimal("1.00")
    multa_maxima: Decimal = Decimal("50.00")
    max_renovacoes: int = 1
