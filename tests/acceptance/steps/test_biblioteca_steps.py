"""Step definitions dos cenários de negócio (empréstimo, multa, reserva e cadastro).

Os passos falam apenas HTTP com o sistema (fixture ``biblioteca``); o estado do
cenário fica no dicionário ``contexto``.
"""

from collections.abc import Callable
from datetime import date
from decimal import Decimal
from typing import Any

import httpx
from pytest_bdd import given, parsers, scenarios, then, when

from tests.acceptance.conftest import Biblioteca, _criado, _ok

scenarios(
    "emprestimo.feature",
    "limite_e_renovacao.feature",
    "reserva.feature",
    "cadastro.feature",
)

Contexto = dict[str, Any]


def _pessoa(biblioteca: Biblioteca, contexto: Contexto, nome: str) -> dict[str, Any]:
    """Usuário identificado pelo nome no cenário (criado na primeira menção)."""
    if nome not in contexto["pessoas"]:
        contexto["pessoas"][nome] = biblioteca.novo_usuario(nome)
    return contexto["pessoas"][nome]  # type: ignore[no-any-return]


# ------------------------------------------------------------------------ Dado
@given(
    parsers.re(r"um livro cadastrado com (?P<exemplares>\d+) exemplar(es)? disponíve(l|is)"),
    converters={"exemplares": int},
)
def livro_cadastrado(biblioteca: Biblioteca, contexto: Contexto, exemplares: int) -> None:
    contexto["livro"] = biblioteca.novo_livro(exemplares)


@given(parsers.parse("um usuário {tipo} ativo sem pendências"))
def usuario_ativo(biblioteca: Biblioteca, contexto: Contexto, tipo: str) -> None:
    contexto["usuario"] = biblioteca.novo_usuario(tipo=tipo)


@given(parsers.parse("que o usuário pegou o livro emprestado há {dias:d} dias"))
def emprestimo_antigo(
    biblioteca: Biblioteca, contexto: Contexto, dias_atras: Callable[[int], date], dias: int
) -> None:
    resposta = biblioteca.emprestar(contexto["usuario"], contexto["livro"], em=dias_atras(dias))
    contexto["emprestimo"] = _criado(resposta)


@given("que o usuário pegou o livro emprestado")
def emprestimo_de_hoje(biblioteca: Biblioteca, contexto: Contexto, hoje: date) -> None:
    contexto["emprestimo"] = _criado(
        biblioteca.emprestar(contexto["usuario"], contexto["livro"], em=hoje)
    )


@given("que o usuário devolveu o livro")
def livro_ja_devolvido(biblioteca: Biblioteca, contexto: Contexto, hoje: date) -> None:
    _ok(biblioteca.devolver(contexto["emprestimo"], em=hoje))


@given("que outro usuário pegou o único exemplar")
def exemplar_com_outro_usuario(biblioteca: Biblioteca, contexto: Contexto, hoje: date) -> None:
    outro = biblioteca.novo_usuario("Outro usuário")
    contexto["emprestimo_de_outro"] = _criado(
        biblioteca.emprestar(outro, contexto["livro"], em=hoje)
    )


@given(parsers.parse("que o usuário já tem {quantidade:d} empréstimos ativos"))
def usuario_no_limite(
    biblioteca: Biblioteca, contexto: Contexto, hoje: date, quantidade: int
) -> None:
    for _ in range(quantidade):
        _criado(biblioteca.emprestar(contexto["usuario"], biblioteca.novo_livro(), em=hoje))


@given(parsers.parse('que "{nome}" reservou o livro'))
def reserva_feita(biblioteca: Biblioteca, contexto: Contexto, nome: str) -> None:
    pessoa = _pessoa(biblioteca, contexto, nome)
    contexto["reservas"][nome] = _criado(biblioteca.reservar(pessoa, contexto["livro"]))


# ---------------------------------------------------------------------- Quando
@when("o usuário solicita o empréstimo do livro", target_fixture="resposta")
def solicitar_emprestimo(biblioteca: Biblioteca, contexto: Contexto, hoje: date) -> httpx.Response:
    resposta = biblioteca.emprestar(contexto["usuario"], contexto["livro"], em=hoje)
    if resposta.status_code == 201:
        contexto["emprestimo"] = resposta.json()
    return resposta


@when("o usuário solicita o empréstimo de mais um livro", target_fixture="resposta")
def solicitar_mais_um(biblioteca: Biblioteca, contexto: Contexto, hoje: date) -> httpx.Response:
    return biblioteca.emprestar(contexto["usuario"], biblioteca.novo_livro(), em=hoje)


@when(parsers.parse('"{nome}" solicita o empréstimo do livro'), target_fixture="resposta")
def pessoa_solicita_emprestimo(
    biblioteca: Biblioteca, contexto: Contexto, hoje: date, nome: str
) -> httpx.Response:
    return biblioteca.emprestar(_pessoa(biblioteca, contexto, nome), contexto["livro"], em=hoje)


@when("o usuário devolve o livro", target_fixture="resposta")
def devolver_livro(biblioteca: Biblioteca, contexto: Contexto, hoje: date) -> httpx.Response:
    return biblioteca.devolver(contexto["emprestimo"], em=hoje)


@when("o exemplar é devolvido", target_fixture="resposta")
def exemplar_devolvido(biblioteca: Biblioteca, contexto: Contexto, hoje: date) -> httpx.Response:
    resposta = biblioteca.devolver(contexto["emprestimo_de_outro"], em=hoje)
    assert resposta.status_code == 200, resposta.text
    return resposta


@when("o usuário renova o empréstimo", target_fixture="resposta")
def renovar_emprestimo(biblioteca: Biblioteca, contexto: Contexto, hoje: date) -> httpx.Response:
    return biblioteca.renovar(contexto["emprestimo"], em=hoje)


@when("o usuário paga a multa", target_fixture="resposta")
def pagar_multa(biblioteca: Biblioteca, contexto: Contexto) -> httpx.Response:
    (multa,) = biblioteca.multas(contexto["usuario"])
    return biblioteca.api.post(f"/multas/{multa['id']}/pagamento")


@when(parsers.parse('"{nome}" solicita a reserva do livro'), target_fixture="resposta")
def solicitar_reserva(biblioteca: Biblioteca, contexto: Contexto, nome: str) -> httpx.Response:
    return biblioteca.reservar(_pessoa(biblioteca, contexto, nome), contexto["livro"])


@when(parsers.parse('"{nome}" cancela a reserva'), target_fixture="resposta")
def cancelar_reserva(biblioteca: Biblioteca, contexto: Contexto, nome: str) -> httpx.Response:
    return biblioteca.api.delete(f"/reservas/{contexto['reservas'][nome]['id']}")


@when(parsers.parse('eu cadastro um livro com o ISBN "{isbn}"'), target_fixture="resposta")
def cadastrar_livro_com_isbn(biblioteca: Biblioteca, isbn: str) -> httpx.Response:
    return biblioteca.cadastrar_livro(isbn=isbn)


@when("eu cadastro um livro com um ISBN válido formatado com hífens", target_fixture="resposta")
def cadastrar_livro_com_hifens(biblioteca: Biblioteca, contexto: Contexto) -> httpx.Response:
    from tests.support import gerar_isbn

    contexto["isbn_informado"] = gerar_isbn(com_hifens=True)
    return biblioteca.cadastrar_livro(isbn=contexto["isbn_informado"])


@when("eu cadastro outro livro com o mesmo ISBN", target_fixture="resposta")
def cadastrar_isbn_repetido(biblioteca: Biblioteca, contexto: Contexto) -> httpx.Response:
    return biblioteca.cadastrar_livro(isbn=contexto["livro"]["isbn"])


@when("eu cadastro outro usuário com o mesmo e-mail", target_fixture="resposta")
def cadastrar_email_repetido(biblioteca: Biblioteca, contexto: Contexto) -> httpx.Response:
    return biblioteca.cadastrar_usuario(email=contexto["usuario"]["email"].upper())


@when(parsers.parse('eu cadastro um usuário com o e-mail "{email}"'), target_fixture="resposta")
def cadastrar_usuario_com_email(biblioteca: Biblioteca, email: str) -> httpx.Response:
    return biblioteca.cadastrar_usuario(email=email)


# ----------------------------------------------------------------------- Então
@then(parsers.parse("o empréstimo deve ser registrado com prazo de {dias:d} dias"))
def verificar_prazo(resposta: httpx.Response, dias: int) -> None:
    assert resposta.status_code == 201, resposta.text
    emprestimo = resposta.json()
    inicio = date.fromisoformat(emprestimo["data_emprestimo"])
    previsto = date.fromisoformat(emprestimo["data_prevista_devolucao"])
    assert emprestimo["status"] == "ativo"
    assert (previsto - inicio).days == dias


@then(parsers.parse("a nova data prevista de devolução deve ser {dias:d} dias após o empréstimo"))
def verificar_nova_data(resposta: httpx.Response, dias: int) -> None:
    emprestimo = resposta.json()
    inicio = date.fromisoformat(emprestimo["data_emprestimo"])
    previsto = date.fromisoformat(emprestimo["data_prevista_devolucao"])
    assert (previsto - inicio).days == dias
    assert emprestimo["renovacoes"] == 1


@then("o livro deve ficar sem exemplares disponíveis")
def verificar_sem_exemplares(biblioteca: Biblioteca, contexto: Contexto) -> None:
    assert biblioteca.livro(contexto["livro"])["exemplares_disponiveis"] == 0


@then(parsers.parse("o livro deve voltar a ter {quantidade:d} exemplar disponível"))
def verificar_exemplares(biblioteca: Biblioteca, contexto: Contexto, quantidade: int) -> None:
    assert biblioteca.livro(contexto["livro"])["exemplares_disponiveis"] == quantidade


@then(parsers.parse('deve ser gerada uma multa de "{valor}"'))
def verificar_multa(
    biblioteca: Biblioteca, contexto: Contexto, resposta: httpx.Response, valor: str
) -> None:
    assert resposta.status_code == 200, resposta.text
    (multa,) = biblioteca.multas(contexto["usuario"])
    assert Decimal(multa["valor"]) == Decimal(valor)
    assert multa["emprestimo_id"] == contexto["emprestimo"]["id"]
    assert multa["data_pagamento"] is None


@then("nenhuma multa deve ser gerada")
def verificar_sem_multa(biblioteca: Biblioteca, contexto: Contexto) -> None:
    assert biblioteca.multas(contexto["usuario"]) == []


@then("o usuário não pode fazer novos empréstimos até pagar a multa")
def verificar_bloqueio(biblioteca: Biblioteca, contexto: Contexto, hoje: date) -> None:
    resposta = biblioteca.emprestar(contexto["usuario"], biblioteca.novo_livro(), em=hoje)
    assert resposta.status_code == 409, resposta.text
    assert resposta.json()["codigo"] == "usuario_com_pendencia"


@then("o usuário pode fazer um novo empréstimo")
def verificar_liberado(biblioteca: Biblioteca, contexto: Contexto, hoje: date) -> None:
    resposta = biblioteca.emprestar(contexto["usuario"], biblioteca.novo_livro(), em=hoje)
    assert resposta.status_code == 201, resposta.text


@then(parsers.parse('a fila de reservas do livro deve conter apenas "{nome}"'))
def verificar_fila(biblioteca: Biblioteca, contexto: Contexto, nome: str) -> None:
    fila = biblioteca.fila(contexto["livro"])
    assert [r["usuario_id"] for r in fila] == [contexto["pessoas"][nome]["id"]]


@then("o ISBN deve ser armazenado apenas com dígitos")
def verificar_isbn_normalizado(resposta: httpx.Response, contexto: Contexto) -> None:
    isbn = resposta.json()["isbn"]
    assert isbn.isdigit()
    assert isbn == contexto["isbn_informado"].replace("-", "")
