"""Teste de carga exploratório com Locust (fora do pipeline).

Uso::

    pip install -e ".[perf]"
    locust -f tests/acceptance/performance/locustfile.py --host http://localhost:8000

TODO(#25): adicionar tarefas para os endpoints de negócio.
"""

from locust import HttpUser, between, task


class UsuarioBiblioteca(HttpUser):
    """Usuário virtual que consulta a API."""

    wait_time = between(0.5, 2)

    @task
    def health(self) -> None:
        """Consulta o /health."""
        self.client.get("/health")
