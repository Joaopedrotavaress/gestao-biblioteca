"""Repositório SQLAlchemy de multas."""

from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from biblioteca.domain.entities import Multa
from biblioteca.domain.exceptions import RecursoNaoEncontradoError
from biblioteca.infra.models import MultaModel


def _para_centavos(valor: Decimal) -> int:
    return int((valor * 100).to_integral_value())


def _para_entidade(modelo: MultaModel) -> Multa:
    return Multa(
        emprestimo_id=modelo.emprestimo_id,
        usuario_id=modelo.usuario_id,
        valor=(Decimal(modelo.valor_centavos) / 100).quantize(Decimal("0.01")),
        data_geracao=modelo.data_geracao,
        data_pagamento=modelo.data_pagamento,
        id=modelo.id,
    )


class SqlAlchemyMultaRepository:
    """Implementa :class:`~biblioteca.repositories.interfaces.MultaRepository`."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def adicionar(self, multa: Multa) -> Multa:
        """Persiste a multa."""
        modelo = MultaModel(
            emprestimo_id=multa.emprestimo_id,
            usuario_id=multa.usuario_id,
            valor_centavos=_para_centavos(multa.valor),
            data_geracao=multa.data_geracao,
            data_pagamento=multa.data_pagamento,
        )
        self._session.add(modelo)
        self._session.flush()
        multa.id = modelo.id
        return multa

    def obter_por_id(self, multa_id: int) -> Multa | None:
        """Busca por id."""
        modelo = self._session.get(MultaModel, multa_id)
        return _para_entidade(modelo) if modelo else None

    def listar_por_usuario(self, usuario_id: int) -> list[Multa]:
        """Todas as multas do usuário."""
        consulta = (
            select(MultaModel).where(MultaModel.usuario_id == usuario_id).order_by(MultaModel.id)
        )
        return [_para_entidade(m) for m in self._session.scalars(consulta)]

    def listar_pendentes_por_usuario(self, usuario_id: int) -> list[Multa]:
        """Multas ainda não pagas do usuário."""
        consulta = (
            select(MultaModel)
            .where(MultaModel.usuario_id == usuario_id, MultaModel.data_pagamento.is_(None))
            .order_by(MultaModel.id)
        )
        return [_para_entidade(m) for m in self._session.scalars(consulta)]

    def atualizar(self, multa: Multa) -> Multa:
        """Atualiza (pagamento)."""
        modelo = self._session.get(MultaModel, multa.id) if multa.id is not None else None
        if modelo is None:
            raise RecursoNaoEncontradoError(f"Multa {multa.id} não encontrada")
        modelo.valor_centavos = _para_centavos(multa.valor)
        modelo.data_pagamento = multa.data_pagamento
        self._session.flush()
        return multa
