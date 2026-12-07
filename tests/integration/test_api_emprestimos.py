"""Testes de integração dos fluxos de empréstimo, devolução, multa, renovação e reserva."""

from fastapi.testclient import TestClient

from biblioteca.config import Settings
from biblioteca.main import create_app
from tests.integration.conftest import Criador


def test_fluxo_de_emprestimo_e_devolucao_em_dia(
    client: TestClient, criar_livro: Criador, criar_usuario: Criador, emprestar: Criador
) -> None:
    usuario, livro = criar_usuario(), criar_livro(exemplares=1)

    emprestimo = emprestar(usuario, livro, em="2026-03-01")

    assert emprestimo["status"] == "ativo"
    assert emprestimo["data_emprestimo"] == "2026-03-01"
    assert emprestimo["data_prevista_devolucao"] == "2026-03-15"
    assert client.get(f"/livros/{livro['id']}").json()["exemplares_disponiveis"] == 0
    assert client.get(f"/usuarios/{usuario['id']}/emprestimos").json() == [emprestimo]

    devolucao = client.post(
        f"/emprestimos/{emprestimo['id']}/devolucao", headers={"X-Data-Simulada": "2026-03-15"}
    )

    assert devolucao.status_code == 200
    assert devolucao.json()["status"] == "devolvido"
    assert devolucao.json()["data_devolucao"] == "2026-03-15"
    assert client.get(f"/livros/{livro['id']}").json()["exemplares_disponiveis"] == 1
    assert client.get(f"/usuarios/{usuario['id']}/emprestimos").json() == []
    assert client.get(f"/usuarios/{usuario['id']}/multas").json() == []


def test_devolucao_atrasada_gera_multa_que_bloqueia_ate_ser_paga(
    client: TestClient, criar_livro: Criador, criar_usuario: Criador, emprestar: Criador
) -> None:
    usuario = criar_usuario()
    emprestimo = emprestar(usuario, criar_livro(), em="2026-03-01")
    client.post(
        f"/emprestimos/{emprestimo['id']}/devolucao", headers={"X-Data-Simulada": "2026-03-21"}
    )

    (multa,) = client.get(f"/usuarios/{usuario['id']}/multas").json()
    assert multa["valor"] == "6.00"
    assert multa["data_pagamento"] is None

    corpo = {"usuario_id": usuario["id"], "livro_id": criar_livro()["id"]}
    bloqueado = client.post("/emprestimos", json=corpo)
    assert bloqueado.status_code == 409
    assert bloqueado.json()["codigo"] == "usuario_com_pendencia"

    pagamento = client.post(f"/multas/{multa['id']}/pagamento")
    assert pagamento.status_code == 200
    assert pagamento.json()["data_pagamento"] is not None
    assert client.post(f"/multas/{multa['id']}/pagamento").json()["codigo"] == "multa_ja_paga"
    assert client.post("/emprestimos", json=corpo).status_code == 201


def test_livro_indisponivel_retorna_409(
    client: TestClient, criar_livro: Criador, criar_usuario: Criador, emprestar: Criador
) -> None:
    livro = criar_livro(exemplares=1)
    emprestar(criar_usuario("Ana"), livro)

    resposta = client.post(
        "/emprestimos", json={"usuario_id": criar_usuario("Bia")["id"], "livro_id": livro["id"]}
    )

    assert resposta.status_code == 409
    assert resposta.json()["codigo"] == "livro_indisponivel"


def test_limite_de_tres_emprestimos_para_aluno(
    client: TestClient, criar_livro: Criador, criar_usuario: Criador, emprestar: Criador
) -> None:
    usuario = criar_usuario()
    for _ in range(3):
        emprestar(usuario, criar_livro())

    resposta = client.post(
        "/emprestimos", json={"usuario_id": usuario["id"], "livro_id": criar_livro()["id"]}
    )

    assert resposta.status_code == 409
    assert resposta.json()["codigo"] == "limite_emprestimos_excedido"


def test_erro_de_negocio_desfaz_a_transacao(
    client: TestClient, criar_livro: Criador, criar_usuario: Criador, emprestar: Criador
) -> None:
    """A fila impede o empréstimo depois das demais validações: nada pode ficar gravado."""
    livro = criar_livro(exemplares=1)
    ana, bia, caio = criar_usuario("Ana"), criar_usuario("Bia"), criar_usuario("Caio")
    emprestimo = emprestar(ana, livro)
    client.post("/reservas", json={"usuario_id": bia["id"], "livro_id": livro["id"]})
    client.post(f"/emprestimos/{emprestimo['id']}/devolucao")

    furou_a_fila = client.post(
        "/emprestimos", json={"usuario_id": caio["id"], "livro_id": livro["id"]}
    )

    assert furou_a_fila.status_code == 409
    assert client.get(f"/livros/{livro['id']}").json()["exemplares_disponiveis"] == 1
    assert client.get(f"/usuarios/{caio['id']}/emprestimos").json() == []


def test_renovacao(
    client: TestClient, criar_livro: Criador, criar_usuario: Criador, emprestar: Criador
) -> None:
    emprestimo = emprestar(criar_usuario(), criar_livro(), em="2026-03-01")
    url = f"/emprestimos/{emprestimo['id']}/renovacao"
    hoje = {"X-Data-Simulada": "2026-03-10"}

    primeira = client.post(url, headers=hoje)
    segunda = client.post(url, headers=hoje)

    assert primeira.status_code == 200
    assert primeira.json()["data_prevista_devolucao"] == "2026-03-29"
    assert primeira.json()["renovacoes"] == 1
    assert segunda.status_code == 409
    assert segunda.json()["codigo"] == "renovacao_nao_permitida"


def test_fila_de_reservas_fifo(
    client: TestClient, criar_livro: Criador, criar_usuario: Criador, emprestar: Criador
) -> None:
    livro = criar_livro(exemplares=1)
    ana, bia, caio = criar_usuario("Ana"), criar_usuario("Bia"), criar_usuario("Caio")
    emprestimo = emprestar(ana, livro)

    reserva_bia = client.post("/reservas", json={"usuario_id": bia["id"], "livro_id": livro["id"]})
    reserva_caio = client.post(
        "/reservas", json={"usuario_id": caio["id"], "livro_id": livro["id"]}
    )
    duplicada = client.post("/reservas", json={"usuario_id": bia["id"], "livro_id": livro["id"]})

    assert reserva_bia.status_code == 201
    assert reserva_bia.json()["status"] == "ativa"
    assert duplicada.status_code == 409
    assert duplicada.json()["codigo"] == "reserva_invalida"
    fila = client.get(f"/livros/{livro['id']}/reservas").json()
    assert [r["usuario_id"] for r in fila] == [bia["id"], caio["id"]]

    client.post(f"/emprestimos/{emprestimo['id']}/devolucao")
    emprestar(bia, livro)

    fila = client.get(f"/livros/{livro['id']}/reservas").json()
    assert [r["id"] for r in fila] == [reserva_caio.json()["id"]]

    cancelada = client.delete(f"/reservas/{reserva_caio.json()['id']}")
    assert cancelada.status_code == 200
    assert cancelada.json()["status"] == "cancelada"
    assert client.get(f"/livros/{livro['id']}/reservas").json() == []


def test_reserva_de_livro_disponivel_retorna_409(
    client: TestClient, criar_livro: Criador, criar_usuario: Criador
) -> None:
    resposta = client.post(
        "/reservas", json={"usuario_id": criar_usuario()["id"], "livro_id": criar_livro()["id"]}
    )

    assert resposta.status_code == 409
    assert resposta.json()["codigo"] == "reserva_invalida"


def test_recursos_inexistentes_retornam_404(client: TestClient) -> None:
    chamadas = [
        ("post", "/emprestimos/9/devolucao"),
        ("post", "/emprestimos/9/renovacao"),
        ("post", "/multas/9/pagamento"),
        ("delete", "/reservas/9"),
        ("get", "/livros/9/reservas"),
    ]
    for metodo, caminho in chamadas:
        resposta = client.request(metodo, caminho)
        assert resposta.status_code == 404, caminho
        assert resposta.json()["codigo"] == "recurso_nao_encontrado"


def test_data_simulada_e_recusada_quando_desabilitada() -> None:
    app = create_app(Settings(app_env="production", database_url="sqlite:///:memory:"))

    with TestClient(app) as client:
        resposta = client.get("/livros", headers={"X-Data-Simulada": "2026-03-01"})
        sem_cabecalho = client.get("/livros")

    assert resposta.status_code == 403
    assert resposta.json()["codigo"] == "data_simulada_desabilitada"
    assert sem_cabecalho.status_code == 200


def test_data_simulada_invalida_retorna_422(client: TestClient) -> None:
    assert client.get("/livros", headers={"X-Data-Simulada": "ontem"}).status_code == 422
