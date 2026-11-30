"""Verificação de saúde (usada pelo HEALTHCHECK do Docker, pelo Render e pelo smoke test)."""

from fastapi import APIRouter, Response, status

from biblioteca import __version__
from biblioteca.api.dependencies import EngineDep, SettingsDep
from biblioteca.api.schemas.health import HealthResponse
from biblioteca.infra.database import check_connection

router = APIRouter(tags=["health"])


@router.get(
    "/health",
    response_model=HealthResponse,
    responses={503: {"model": HealthResponse, "description": "Banco indisponível"}},
)
def health(response: Response, engine: EngineDep, settings: SettingsDep) -> HealthResponse:
    """Retorna versão, commit implantado e estado do banco de dados."""
    banco_ok = check_connection(engine)
    if not banco_ok:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return HealthResponse(
        status="ok" if banco_ok else "degradado",
        version=__version__,
        commit=settings.git_sha,
        database="ok" if banco_ok else "indisponivel",
    )
