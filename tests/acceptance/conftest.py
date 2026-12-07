"""Fixtures e passos compartilhados dos testes de aceitação.

Se a variável ``BASE_URL`` estiver definida (pipeline: container Docker;
ou a URL de um ambiente implantado), os testes falam HTTP de verdade com ela.
Caso contrário, usam a aplicação in-process — útil para rodar localmente sem Docker.

O sistema sob teste é **compartilhado** entre os cenários, então todo cenário
cria os próprios dados (ISBNs e e-mails únicos) e nunca depende de banco vazio.

Atrasos são simulados com o cabeçalho ``X-Data-Simulada`` (aceito apenas quando
o servidor roda com ``PERMITIR_DATA_SIMULADA=true``): cada requisição informa
que dia é "hoje", o que torna os cenários independentes do fuso do servidor.
"""

import os
from collections.abc import Iterator
from datetime import date, timedelta
from typing import Any

import httpx
import pytest
from fastapi.testclient import TestClient
from pytest_bdd import parsers, then

from biblioteca.config import Settings
from biblioteca.main import create_app
from tests.support import gerar_email, gerar_isbn

CABECALHO_DATA = "X-Data-Simulada"


@pytest.fixture(scope="session")
def api() -> Iterator[httpx.Client]:
    """Cliente HTTP apontando para o sistema sob teste."""
    base_url = os.getenv("BASE_URL")
    if base_url:
        with httpx.Client(base_url=base_url, timeout=10.0) as cliente:
            yield cliente
    else:
        settings = Settings(
            app_env="test", database_url="sqlite:///:memory:", permitir_data_simulada=True
        )
        with TestClient(create_app(settings)) as cliente_local:
            yield cliente_local


@pytest.fixture
def contexto() -> dict[str, Any]:
    """Estado compartilhado entre os passos de um cenário BDD."""
    return {"pessoas": {}, "reservas": {}}


@pytest.fixture
def hoje() -> date:
    """Dia em que o cenário acontece (enviado ao servidor em ``X-Data-Simulada``)."""
    return date.today()


class Biblioteca:
    """Atalhos de alto nível sobre a API, usados pelos passos e pelo teste de desempenho."""

    def __init__(self, api: httpx.Client) -> None:
        self.api = api

    def cadastrar_livro(self, exemplares: int = 1, isbn: str | None = None) -> httpx.Response:
        return self.api.post(
            "/livros",
            json={
                "titulo": "Livro de teste de aceitação",
                "isbn": isbn or gerar_isbn(),
                "ano_publicacao": 2001,
                "exemplares": exemplares,
            },
        )

    def cadastrar_usuario(
        self, nome: str = "Usuário de teste", tipo: str = "aluno", email: str | None = None
    ) -> httpx.Response:
        return self.api.post(
            "/usuarios", json={"nome": nome, "email": email or gerar_email(), "tipo": tipo}
        )

    def novo_livro(self, exemplares: int = 1) -> dict[str, Any]:
        return _criado(self.cadastrar_livro(exemplares))

    def novo_usuario(self, nome: str = "Usuário de teste", tipo: str = "aluno") -> dict[str, Any]:
        return _criado(self.cadastrar_usuario(nome, tipo))

    def emprestar(self, usuario: dict[str, Any], livro: dict[str, Any], em: date) -> httpx.Response:
        return self.api.post(
            "/emprestimos",
            json={"usuario_id": usuario["id"], "livro_id": livro["id"]},
            headers={CABECALHO_DATA: em.isoformat()},
        )

    def devolver(self, emprestimo: dict[str, Any], em: date) -> httpx.Response:
        return self.api.post(
            f"/emprestimos/{emprestimo['id']}/devolucao", headers={CABECALHO_DATA: em.isoformat()}
        )

    def renovar(self, emprestimo: dict[str, Any], em: date) -> httpx.Response:
        return self.api.post(
            f"/emprestimos/{emprestimo['id']}/renovacao", headers={CABECALHO_DATA: em.isoformat()}
        )

    def reservar(self, usuario: dict[str, Any], livro: dict[str, Any]) -> httpx.Response:
        return self.api.post(
            "/reservas", json={"usuario_id": usuario["id"], "livro_id": livro["id"]}
        )

    def multas(self, usuario: dict[str, Any]) -> list[dict[str, Any]]:
        return _ok(self.api.get(f"/usuarios/{usuario['id']}/multas"))  # type: ignore[no-any-return]

    def livro(self, livro: dict[str, Any]) -> dict[str, Any]:
        return _ok(self.api.get(f"/livros/{livro['id']}"))  # type: ignore[no-any-return]

    def fila(self, livro: dict[str, Any]) -> list[dict[str, Any]]:
        return _ok(self.api.get(f"/livros/{livro['id']}/reservas"))  # type: ignore[no-any-return]


def _criado(resposta: httpx.Response) -> dict[str, Any]:
    assert resposta.status_code == 201, (
        f"pré-condição falhou: {resposta.status_code} {resposta.text}"
    )
    return resposta.json()  # type: ignore[no-any-return]


def _ok(resposta: httpx.Response) -> Any:
    assert resposta.status_code == 200, f"consulta falhou: {resposta.status_code} {resposta.text}"
    return resposta.json()


@pytest.fixture
def biblioteca(api: httpx.Client) -> Biblioteca:
    """Fachada da API para os passos."""
    return Biblioteca(api)


@pytest.fixture
def dias_atras(hoje: date) -> Any:
    """``dias_atras(20)`` -> data de 20 dias antes do dia do cenário."""
    return lambda dias: hoje - timedelta(days=dias)


# ---------------------------------------------------------------- passos comuns
@then(parsers.parse("a resposta deve ter o código {codigo:d}"))
def verificar_codigo(resposta: httpx.Response, codigo: int) -> None:
    assert resposta.status_code == codigo, resposta.text


@then(parsers.parse('o erro informado deve ser "{codigo}"'))
def verificar_codigo_de_erro(resposta: httpx.Response, codigo: str) -> None:
    assert resposta.json()["codigo"] == codigo, resposta.text
