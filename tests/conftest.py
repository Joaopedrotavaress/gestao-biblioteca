"""Fixtures compartilhadas por todas as suítes.

Os testes são marcados automaticamente pelo diretório (``unit``,
``integration``, ``acceptance``), permitindo ``pytest -m unit`` etc.

TODO(#19): adicionar factories (livro_factory, usuario_factory...),
repositórios fake em memória que implementem os Protocols de
``biblioteca.repositories.interfaces`` e um relógio fixo.
"""

from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from biblioteca.config import Settings
from biblioteca.main import create_app

_TESTS_DIR = Path(__file__).parent
_MARCADORES_POR_PASTA = {"unit": "unit", "integration": "integration", "acceptance": "acceptance"}


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """Aplica o marker de acordo com a pasta do teste."""
    for item in items:
        partes = Path(item.fspath).relative_to(_TESTS_DIR).parts
        if partes and partes[0] in _MARCADORES_POR_PASTA:
            item.add_marker(getattr(pytest.mark, _MARCADORES_POR_PASTA[partes[0]]))


@pytest.fixture
def settings() -> Settings:
    """Configuração de teste com SQLite em memória."""
    return Settings(app_env="test", database_url="sqlite:///:memory:", git_sha="test-sha")


@pytest.fixture
def app(settings: Settings) -> FastAPI:
    """Aplicação criada pela factory com a configuração de teste."""
    return create_app(settings)


@pytest.fixture
def client(app: FastAPI) -> Iterator[TestClient]:
    """Cliente HTTP in-process."""
    with TestClient(app) as test_client:
        yield test_client
