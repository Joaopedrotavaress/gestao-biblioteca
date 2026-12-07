"""Fixtures dos testes de integração: atalhos para montar dados via API."""

from collections.abc import Callable
from typing import Any

import pytest
from fastapi.testclient import TestClient

from tests.support import gerar_email, gerar_isbn

Criador = Callable[..., dict[str, Any]]


@pytest.fixture
def criar_livro(client: TestClient) -> Criador:
    """``criar_livro(exemplares=2)`` -> JSON do livro criado."""

    def criar(titulo: str = "Dom Casmurro", exemplares: int = 1, **extra: Any) -> dict[str, Any]:
        corpo = {
            "titulo": titulo,
            "isbn": gerar_isbn(),
            "ano_publicacao": 1899,
            "exemplares": exemplares,
            **extra,
        }
        resposta = client.post("/livros", json=corpo)
        assert resposta.status_code == 201, resposta.text
        return resposta.json()  # type: ignore[no-any-return]

    return criar


@pytest.fixture
def criar_usuario(client: TestClient) -> Criador:
    """``criar_usuario(tipo="professor")`` -> JSON do usuário criado."""

    def criar(nome: str = "Ana Souza", tipo: str = "aluno") -> dict[str, Any]:
        resposta = client.post(
            "/usuarios", json={"nome": nome, "email": gerar_email(), "tipo": tipo}
        )
        assert resposta.status_code == 201, resposta.text
        return resposta.json()  # type: ignore[no-any-return]

    return criar


@pytest.fixture
def emprestar(client: TestClient) -> Criador:
    """``emprestar(usuario, livro, em="2026-03-01")`` -> JSON do empréstimo."""

    def criar(
        usuario: dict[str, Any], livro: dict[str, Any], em: str | None = None
    ) -> dict[str, Any]:
        resposta = client.post(
            "/emprestimos",
            json={"usuario_id": usuario["id"], "livro_id": livro["id"]},
            headers={"X-Data-Simulada": em} if em else {},
        )
        assert resposta.status_code == 201, resposta.text
        return resposta.json()  # type: ignore[no-any-return]

    return criar
