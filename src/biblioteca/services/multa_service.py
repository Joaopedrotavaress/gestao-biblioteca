"""Casos de uso de multas por atraso."""

from datetime import date
from decimal import Decimal

from biblioteca.domain.entities import Emprestimo, Multa
from biblioteca.domain.exceptions import RecursoNaoEncontradoError
from biblioteca.domain.politicas import PoliticaBiblioteca, Relogio
from biblioteca.repositories.interfaces import MultaRepository

_CENTAVO = Decimal("0.01")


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
        if dias_atraso <= 0:
            return Decimal("0.00")
        valor = min(dias_atraso * self._politica.multa_diaria, self._politica.multa_maxima)
        return valor.quantize(_CENTAVO)

    def gerar_para_emprestimo(self, emprestimo: Emprestimo) -> Multa | None:
        """Gera e persiste a multa se o empréstimo foi devolvido com atraso."""
        if emprestimo.data_devolucao is None or emprestimo.id is None:
            return None
        valor = self.calcular_valor(emprestimo.dias_atraso(emprestimo.data_devolucao))
        if valor <= 0:
            return None
        multa = Multa(
            emprestimo_id=emprestimo.id,
            usuario_id=emprestimo.usuario_id,
            valor=valor,
            data_geracao=emprestimo.data_devolucao,
        )
        return self._multas.adicionar(multa)

    def pagar(self, multa_id: int) -> Multa:
        """Quita a multa (``RecursoNaoEncontradoError`` se não existir)."""
        multa = self._multas.obter_por_id(multa_id)
        if multa is None:
            raise RecursoNaoEncontradoError(f"Multa {multa_id} não encontrada")
        multa.pagar(self._relogio())
        return self._multas.atualizar(multa)

    def possui_pendencias(self, usuario_id: int) -> bool:
        """``True`` se o usuário tem alguma multa não paga."""
        return bool(self._multas.listar_pendentes_por_usuario(usuario_id))

    def listar_do_usuario(self, usuario_id: int) -> list[Multa]:
        """Todas as multas do usuário."""
        return self._multas.listar_por_usuario(usuario_id)
