"""Step definitions do cenário de disponibilidade (walking skeleton)."""

import httpx
from pytest_bdd import given, parsers, scenarios, then, when

scenarios("health.feature")


@given("que a API da biblioteca está em execução")
def api_em_execucao(api: httpx.Client) -> None:
    assert api is not None


@when("eu consulto o endpoint de saúde", target_fixture="resposta")
def consultar_saude(api: httpx.Client) -> httpx.Response:
    return api.get("/health")


@then(parsers.parse("a resposta deve ter o código {codigo:d}"))
def verificar_codigo(resposta: httpx.Response, codigo: int) -> None:
    assert resposta.status_code == codigo


@then(parsers.parse('o status informado deve ser "{status}"'))
def verificar_status(resposta: httpx.Response, status: str) -> None:
    assert resposta.json()["status"] == status


@then(parsers.parse('o banco de dados deve estar "{estado}"'))
def verificar_banco(resposta: httpx.Response, estado: str) -> None:
    assert resposta.json()["database"] == estado
