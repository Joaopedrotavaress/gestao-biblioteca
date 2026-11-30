"""Fixtures dos testes de aceitação.

Se a variável ``BASE_URL`` estiver definida (pipeline: container Docker;
ou a URL do Render), os testes falam HTTP de verdade com ela. Caso contrário,
usam a aplicação in-process — útil para rodar localmente sem Docker.
"""

import os
from collections.abc import Iterator

import httpx
import pytest
from fastapi.testclient import TestClient

from biblioteca.config import Settings
from biblioteca.main import create_app


@pytest.fixture(scope="session")
def api() -> Iterator[httpx.Client]:
    """Cliente HTTP apontando para o sistema sob teste."""
    base_url = os.getenv("BASE_URL")
    if base_url:
        with httpx.Client(base_url=base_url, timeout=10.0) as cliente:
            yield cliente
    else:
        app = create_app(Settings(app_env="test", database_url="sqlite:///:memory:"))
        with TestClient(app) as cliente_local:
            yield cliente_local


@pytest.fixture
def contexto() -> dict[str, object]:
    """Estado compartilhado entre os passos de um cenário BDD."""
    return {}
