"""Schema da verificação de saúde."""

from typing import Literal

from pydantic import BaseModel


class HealthResponse(BaseModel):
    """Resposta de ``GET /health``."""

    status: Literal["ok", "degradado"]
    version: str
    commit: str
    database: Literal["ok", "indisponivel"]
