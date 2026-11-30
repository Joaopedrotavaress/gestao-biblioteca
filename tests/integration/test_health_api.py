"""Testes de integração do endpoint /health (API + SQLite em memória)."""

from pathlib import Path

from fastapi import APIRouter
from fastapi.testclient import TestClient

from biblioteca import __version__
from biblioteca.config import Settings
from biblioteca.main import create_app


def test_health_retorna_200_com_versao_e_commit(client: TestClient) -> None:
    resposta = client.get("/health")

    assert resposta.status_code == 200
    assert resposta.json() == {
        "status": "ok",
        "version": __version__,
        "commit": "test-sha",
        "database": "ok",
    }


def test_health_retorna_503_quando_banco_indisponivel(tmp_path: Path) -> None:
    banco_inacessivel = tmp_path / "pasta-inexistente" / "db.sqlite"
    app = create_app(Settings(database_url=f"sqlite:///{banco_inacessivel}"))

    with TestClient(app) as client:
        resposta = client.get("/health")

    assert resposta.status_code == 503
    assert resposta.json()["database"] == "indisponivel"


def test_funcionalidade_nao_implementada_retorna_501(client: TestClient) -> None:
    router = APIRouter()

    @router.get("/_stub")
    def stub() -> None:
        raise NotImplementedError

    client.app.include_router(router)  # type: ignore[attr-defined]

    resposta = client.get("/_stub")

    assert resposta.status_code == 501
    assert resposta.json()["path"] == "/_stub"


def test_openapi_documenta_os_recursos(client: TestClient) -> None:
    caminhos = client.get("/openapi.json").json()["paths"]

    for caminho in ("/health", "/livros", "/usuarios", "/emprestimos"):
        assert caminho in caminhos
