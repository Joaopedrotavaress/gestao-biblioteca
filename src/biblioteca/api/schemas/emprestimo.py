"""DTOs de empréstimos, reservas e multas."""

from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict

from biblioteca.domain.entities import StatusEmprestimo, StatusReserva


class EmprestimoCreate(BaseModel):
    """Entrada para novo empréstimo."""

    model_config = ConfigDict(json_schema_extra={"examples": [{"usuario_id": 1, "livro_id": 1}]})

    usuario_id: int
    livro_id: int


class EmprestimoRead(BaseModel):
    """Saída de empréstimo."""

    model_config = ConfigDict(from_attributes=True)
    id: int
    usuario_id: int
    livro_id: int
    data_emprestimo: date
    data_prevista_devolucao: date
    data_devolucao: date | None
    renovacoes: int
    status: StatusEmprestimo


class ReservaCreate(BaseModel):
    """Entrada para nova reserva."""

    model_config = ConfigDict(json_schema_extra={"examples": [{"usuario_id": 2, "livro_id": 1}]})

    usuario_id: int
    livro_id: int


class ReservaRead(BaseModel):
    """Saída de reserva."""

    model_config = ConfigDict(from_attributes=True)
    id: int
    usuario_id: int
    livro_id: int
    data_reserva: date
    status: StatusReserva


class MultaRead(BaseModel):
    """Saída de multa."""

    model_config = ConfigDict(from_attributes=True)
    id: int
    emprestimo_id: int
    usuario_id: int
    valor: Decimal
    data_geracao: date
    data_pagamento: date | None
