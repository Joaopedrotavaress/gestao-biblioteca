"""Teste de aceitação NÃO funcional: tempo de resposta.

Critério: p95 da latência de ``GET /health`` abaixo de 500 ms em 50 requisições.

TODO(#25): estender para endpoints de negócio (``GET /livros``,
``POST /emprestimos``) e documentar o resultado no Plano de GC.
"""

import statistics
import time

import httpx

N_REQUISICOES = 50
LIMITE_P95_MS = 500.0


def _p95(amostras: list[float]) -> float:
    return statistics.quantiles(amostras, n=100, method="inclusive")[94]


def test_p95_do_health_abaixo_de_500ms(api: httpx.Client) -> None:
    api.get("/health")  # aquecimento
    latencias_ms: list[float] = []

    for _ in range(N_REQUISICOES):
        inicio = time.perf_counter()
        resposta = api.get("/health")
        latencias_ms.append((time.perf_counter() - inicio) * 1000)
        assert resposta.status_code == 200

    p95 = _p95(latencias_ms)
    print(f"p95={p95:.1f} ms | mediana={statistics.median(latencias_ms):.1f} ms")
    assert p95 < LIMITE_P95_MS, f"p95 de {p95:.1f} ms excede {LIMITE_P95_MS} ms"
