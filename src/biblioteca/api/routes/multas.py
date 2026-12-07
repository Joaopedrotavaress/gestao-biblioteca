"""Rotas de multas."""

from fastapi import APIRouter

from biblioteca.api.dependencies import MultaServiceDep
from biblioteca.api.errors import RESPOSTAS_DE_ERRO
from biblioteca.api.schemas.emprestimo import MultaRead

router = APIRouter(prefix="/multas", tags=["multas"], responses=RESPOSTAS_DE_ERRO)


@router.post("/{multa_id}/pagamento", response_model=MultaRead)
def pagar_multa(multa_id: int, service: MultaServiceDep) -> MultaRead:
    """Registra o pagamento de uma multa."""
    return MultaRead.model_validate(service.pagar(multa_id))
