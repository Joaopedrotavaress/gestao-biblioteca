"""Testes de integração das rotas de usuários."""

from fastapi.testclient import TestClient

from tests.integration.conftest import Criador


def test_cadastra_lista_e_obtem_usuario(client: TestClient) -> None:
    resposta = client.post(
        "/usuarios", json={"nome": "Ana Souza", "email": "Ana@Exemplo.com", "tipo": "professor"}
    )

    assert resposta.status_code == 201
    usuario = resposta.json()
    assert usuario == {
        "id": 1,
        "nome": "Ana Souza",
        "email": "ana@exemplo.com",
        "tipo": "professor",
        "ativo": True,
    }
    assert client.get("/usuarios").json() == [usuario]
    assert client.get("/usuarios/1").json() == usuario


def test_email_duplicado_retorna_409(client: TestClient) -> None:
    corpo = {"nome": "Ana", "email": "ana@exemplo.com"}
    client.post("/usuarios", json=corpo)

    resposta = client.post("/usuarios", json={**corpo, "email": "ANA@exemplo.com"})

    assert resposta.status_code == 409
    assert resposta.json()["codigo"] == "duplicidade"


def test_email_invalido_retorna_422(client: TestClient) -> None:
    resposta = client.post("/usuarios", json={"nome": "Ana", "email": "sem-arroba"})

    assert resposta.status_code == 422
    assert resposta.json()["codigo"] == "email_invalido"


def test_usuario_inexistente_retorna_404(client: TestClient) -> None:
    for caminho in ("/usuarios/9", "/usuarios/9/emprestimos", "/usuarios/9/multas"):
        assert client.get(caminho).status_code == 404, caminho


def test_desativacao_bloqueia_novos_emprestimos(
    client: TestClient, criar_livro: Criador, criar_usuario: Criador
) -> None:
    usuario, livro = criar_usuario(), criar_livro()

    desativado = client.post(f"/usuarios/{usuario['id']}/desativacao")
    emprestimo = client.post(
        "/emprestimos", json={"usuario_id": usuario["id"], "livro_id": livro["id"]}
    )

    assert desativado.json()["ativo"] is False
    assert emprestimo.status_code == 409
    assert emprestimo.json()["codigo"] == "usuario_com_pendencia"


def test_nao_desativa_usuario_com_emprestimo_ativo(
    client: TestClient, criar_livro: Criador, criar_usuario: Criador, emprestar: Criador
) -> None:
    usuario = criar_usuario()
    emprestar(usuario, criar_livro())

    resposta = client.post(f"/usuarios/{usuario['id']}/desativacao")

    assert resposta.status_code == 409
    assert client.get(f"/usuarios/{usuario['id']}").json()["ativo"] is True
