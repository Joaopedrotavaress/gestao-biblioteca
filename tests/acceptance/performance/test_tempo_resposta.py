"""Teste de aceitação NÃO funcional: tempo de resposta.

Critério: o percentil 95 (p95) da latência, medido em 50 requisições
sequenciais, deve ficar abaixo de 500 ms em:

* ``GET /health`` — verificação de saúde;
* ``GET /livros`` — consulta ao acervo;
* ``POST /emprestimos`` — operação de escrita com todas as regras de negócio.

O critério e os resultados medidos estão documentados em
``docs/desempenho.md``. Para carga concorrente (exploratória, fora do
pipeline), veja ``locustfile.py``.
"""

import statistics
import time
from collections.abc import Callable
from datetime import date

import httpx

from tests.acceptance.conftest import Biblioteca

N_REQUISICOES = 50
LIMITE_P95_MS = 500.0


def _p95(amostras: list[float]) -> float:
    return statistics.quantiles(amostras, n=100, method="inclusive")[94]


def _medir(nome: str, chamadas: list[Callable[[], httpx.Response]], status: int) -> float:
    """Executa as chamadas cronometrando cada uma; devolve o p95 em milissegundos."""
    latencias_ms: list[float] = []
    for chamada in chamadas:
        inicio = time.perf_counter()
        resposta = chamada()
        latencias_ms.append((time.perf_counter() - inicio) * 1000)
        assert resposta.status_code == status, resposta.text

    p95 = _p95(latencias_ms)
    print(
        f"\n[desempenho] {nome}: n={len(latencias_ms)} "
        f"mediana={statistics.median(latencias_ms):.1f} ms "
        f"p95={p95:.1f} ms max={max(latencias_ms):.1f} ms (limite {LIMITE_P95_MS:.0f} ms)"
    )
    return p95


def test_p95_do_health_abaixo_de_500ms(api: httpx.Client) -> None:
    api.get("/health")  # aquecimento

    p95 = _medir("GET /health", [lambda: api.get("/health")] * N_REQUISICOES, status=200)

    assert p95 < LIMITE_P95_MS, f"p95 de {p95:.1f} ms excede {LIMITE_P95_MS} ms"


def test_p95_da_listagem_de_livros_abaixo_de_500ms(
    api: httpx.Client, biblioteca: Biblioteca
) -> None:
    for _ in range(10):  # garante um acervo mínimo mesmo em banco recém-criado
        biblioteca.novo_livro()
    api.get("/livros")  # aquecimento

    p95 = _medir("GET /livros", [lambda: api.get("/livros")] * N_REQUISICOES, status=200)

    assert p95 < LIMITE_P95_MS, f"p95 de {p95:.1f} ms excede {LIMITE_P95_MS} ms"


def test_p95_do_emprestimo_abaixo_de_500ms(biblioteca: Biblioteca, hoje: date) -> None:
    # Preparação fora da medição: um livro com estoque e um usuário por requisição
    # (o limite de empréstimos simultâneos impede reutilizar o mesmo usuário).
    livro = biblioteca.novo_livro(exemplares=N_REQUISICOES + 1)
    usuarios = [biblioteca.novo_usuario() for _ in range(N_REQUISICOES + 1)]
    biblioteca.emprestar(usuarios.pop(), livro, em=hoje)  # aquecimento

    chamadas = [lambda u=u: biblioteca.emprestar(u, livro, em=hoje) for u in usuarios]
    p95 = _medir("POST /emprestimos", chamadas, status=201)

    assert p95 < LIMITE_P95_MS, f"p95 de {p95:.1f} ms excede {LIMITE_P95_MS} ms"
    assert biblioteca.livro(livro)["exemplares_disponiveis"] == 0
