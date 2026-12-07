"""Teste de carga exploratório com Locust (fora do pipeline).

Uso::

    pip install -e ".[perf]"
    docker compose up -d --build
    locust -f tests/acceptance/performance/locustfile.py --host http://localhost:8000

Sem interface gráfica (20 usuários virtuais por 1 minuto)::

    locust -f tests/acceptance/performance/locustfile.py --host http://localhost:8000 \
        --headless -u 20 -r 5 -t 1m

Cada usuário virtual se cadastra, consulta o acervo com frequência e,
de vez em quando, cadastra um livro, pega-o emprestado e o devolve.
"""

import itertools
import uuid

from locust import HttpUser, between, task

_sequencia = itertools.count(uuid.uuid4().int % 1_000_000)


def _isbn_unico() -> str:
    """ISBN-13 válido (dígito verificador com pesos 1 e 3)."""
    doze = f"97865{next(_sequencia) % 10_000_000:07d}"
    soma = sum(int(d) * (1 if i % 2 == 0 else 3) for i, d in enumerate(doze))
    return doze + str((10 - soma % 10) % 10)


class UsuarioBiblioteca(HttpUser):
    """Usuário virtual da biblioteca."""

    wait_time = between(0.5, 2)
    usuario_id: int | None = None

    def on_start(self) -> None:
        """Cadastra o usuário virtual."""
        resposta = self.client.post(
            "/usuarios",
            json={"nome": "Usuário de carga", "email": f"carga.{uuid.uuid4().hex}@exemplo.com"},
        )
        if resposta.status_code == 201:
            self.usuario_id = resposta.json()["id"]

    @task(1)
    def health(self) -> None:
        """Consulta o /health."""
        self.client.get("/health")

    @task(6)
    def listar_livros(self) -> None:
        """Consulta o acervo completo."""
        self.client.get("/livros")

    @task(3)
    def listar_disponiveis(self) -> None:
        """Consulta apenas os livros com exemplar disponível."""
        self.client.get("/livros?disponiveis=true", name="/livros?disponiveis=true")

    @task(2)
    def emprestar_e_devolver(self) -> None:
        """Cadastra um livro, pega-o emprestado e o devolve."""
        if self.usuario_id is None:
            return
        livro = self.client.post(
            "/livros",
            json={"titulo": "Livro de carga", "isbn": _isbn_unico(), "ano_publicacao": 2001},
        )
        if livro.status_code != 201:
            return
        emprestimo = self.client.post(
            "/emprestimos", json={"usuario_id": self.usuario_id, "livro_id": livro.json()["id"]}
        )
        if emprestimo.status_code == 201:
            self.client.post(
                f"/emprestimos/{emprestimo.json()['id']}/devolucao",
                name="/emprestimos/[id]/devolucao",
            )
