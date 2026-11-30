"""Casos de uso de multas por atraso."""

from datetime import date
from decimal import Decimal

from biblioteca.domain.entities import Emprestimo, Multa
from biblioteca.domain.politicas import PoliticaBiblioteca, Relogio
from biblioteca.repositories.interfaces import MultaRepository


class MultaService:
    """Cálculo, geração e pagamento de multas."""

    def __init__(
        self,
        multas: MultaRepository,
        politica: PoliticaBiblioteca,
        relogio: Relogio = date.today,
    ) -> None:
        self._multas = multas
        self._politica = politica
        self._relogio = relogio

    def calcular_valor(self, dias_atraso: int) -> Decimal:
        """``dias_atraso * multa_diaria`` limitado a ``multa_maxima``; 0 se sem atraso."""
        # TODO(#13)
        raise NotImplementedError

    def gerar_para_emprestimo(self, emprestimo: Emprestimo) -> Multa | None:
        """Gera e persiste a multa se o empréstimo foi devolvido com atraso."""
        # TODO(#13)
        raise NotImplementedError

    def pagar(self, multa_id: int) -> Multa:
        """Quita a multa (``RecursoNaoEncontradoError`` se não existir)."""
        # TODO(#13)
        raise NotImplementedError

    def possui_pendencias(self, usuario_id: int) -> bool:
        """``True`` se o usuário tem alguma multa não paga."""
        # TODO(#13)
        raise NotImplementedError

    def listar_do_usuario(self, usuario_id: int) -> list[Multa]:
        """Todas as multas do usuário."""
        # TODO(#13)
        raise NotImplementedError
