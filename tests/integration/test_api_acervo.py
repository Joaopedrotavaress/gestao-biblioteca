"""Testes de integração das rotas de acervo (API + SQLite em memória)."""

from fastapi.testclient import TestClient

from tests.integration.conftest import Criador
from tests.support import gerar_isbn


def test_cadastra_autor_e_livro_com_autores(client: TestClient) -> None:
    autor = client.post("/autores", json={"nome": "Machado de Assis", "nacionalidade": "Brasil"})
    assert autor.status_code == 201

    resposta = client.post(
        "/livros",
        json={
            "titulo": "Dom Casmurro",
            "isbn": "978-85-359-1484-9",
            "ano_publicacao": 1899,
            "autor_ids": [autor.json()["id"]],
            "exemplares": 2,
        },
    )

    assert resposta.status_code == 201
    livro = resposta.json()
    assert livro["isbn"] == "9788535914849"
    assert (livro["exemplares_total"], livro["exemplares_disponiveis"]) == (2, 2)
    assert livro["autores"] == [{"id": 1, "nome": "Machado de Assis", "nacionalidade": "Brasil"}]
    assert client.get(f"/livros/{livro['id']}").json() == livro


def test_isbn_invalido_retorna_422_com_codigo_de_erro(client: TestClient) -> None:
    resposta = client.post(
        "/livros", json={"titulo": "X", "isbn": "978-85-359-1484-0", "ano_publicacao": 1899}
    )

    assert resposta.status_code == 422
    assert resposta.json()["codigo"] == "isbn_invalido"


def test_isbn_duplicado_retorna_409(client: TestClient) -> None:
    corpo = {"titulo": "Dom Casmurro", "isbn": gerar_isbn(), "ano_publicacao": 1899}
    assert client.post("/livros", json=corpo).status_code == 201

    resposta = client.post("/livros", json=corpo)

    assert resposta.status_code == 409
    assert resposta.json()["codigo"] == "duplicidade"


def test_autor_inexistente_retorna_404_e_nao_cria_o_livro(client: TestClient) -> None:
    resposta = client.post(
        "/livros",
        json={"titulo": "X", "isbn": gerar_isbn(), "ano_publicacao": 1899, "autor_ids": [99]},
    )

    assert resposta.status_code == 404
    assert client.get("/livros").json() == []


def test_validacao_do_schema_retorna_422(client: TestClient) -> None:
    resposta = client.post(
        "/livros", json={"titulo": "", "isbn": gerar_isbn(), "ano_publicacao": 1899}
    )

    assert resposta.status_code == 422


def test_livro_inexistente_retorna_404(client: TestClient) -> None:
    resposta = client.get("/livros/999")

    assert resposta.status_code == 404
    assert resposta.json() == {
        "codigo": "recurso_nao_encontrado",
        "mensagem": "Livro 999 não encontrado",
    }


def test_lista_e_filtra_disponiveis(
    client: TestClient, criar_livro: Criador, criar_usuario: Criador, emprestar: Criador
) -> None:
    emprestado = criar_livro("Emprestado")
    livre = criar_livro("Livre")
    emprestar(criar_usuario(), emprestado)

    todos = client.get("/livros").json()
    disponiveis = client.get("/livros", params={"disponiveis": "true"}).json()

    assert [x["id"] for x in todos] == [emprestado["id"], livre["id"]]
    assert [x["id"] for x in disponiveis] == [livre["id"]]


def test_adiciona_exemplares(client: TestClient, criar_livro: Criador) -> None:
    livro = criar_livro(exemplares=1)

    resposta = client.post(f"/livros/{livro['id']}/exemplares", json={"quantidade": 2})

    assert resposta.status_code == 200
    assert resposta.json()["exemplares_total"] == 3
    assert client.get(f"/livros/{livro['id']}").json()["exemplares_disponiveis"] == 3
