# Requisito não funcional: tempo de resposta

## Critério de aceitação

> O percentil 95 (p95) da latência deve ser **menor que 500 ms**, medido em 50 requisições
> sequenciais, nos endpoints `GET /health`, `GET /livros` e `POST /emprestimos`.

O critério é verificado **automaticamente** na etapa de aceitação do pipeline
(`acceptance-stage`), contra o container Docker candidato, pelo arquivo
`tests/acceptance/performance/test_tempo_resposta.py`. Se algum p95 ultrapassar o limite,
o pipeline falha e a imagem não é lançada.

## Resultados medidos

Medição local de 06/12/2026, com a API em um processo `uvicorn` separado, SQLite em
arquivo e os testes falando HTTP real (`BASE_URL=http://127.0.0.1:8765 pytest -m acceptance -s`):

| Endpoint | Requisições | Mediana | p95 | Máximo | Limite | Situação |
|---|---|---|---|---|---|---|
| `GET /health` | 50 | 1,6 ms | 1,9 ms | 2,2 ms | 500 ms | ✔ |
| `GET /livros` | 50 | 3,5 ms | 3,8 ms | 4,3 ms | 500 ms | ✔ |
| `POST /emprestimos` | 50 | 14,1 ms | 24,1 ms | 26,4 ms | 500 ms | ✔ |

Os números do pipeline ficam no log do passo *Testes de aceitação* de cada execução
(linhas `[desempenho] ...`) e no relatório JUnit publicado como artefato.

## Teste de carga exploratório (fora do pipeline)

Para observar o comportamento com usuários concorrentes:

```bash
pip install -e ".[perf]"
docker compose up -d --build
locust -f tests/acceptance/performance/locustfile.py --host http://localhost:8000 \
    --headless -u 20 -r 5 -t 1m
```

O `locustfile.py` simula usuários que consultam o acervo e fazem o ciclo
cadastro de livro → empréstimo → devolução. Não é um gate: serve para investigar
gargalos (por exemplo, a escrita concorrente no SQLite) antes de trocar de banco.
