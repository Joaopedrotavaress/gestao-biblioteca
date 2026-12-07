# Apresentação (máx. 10 min)

* **Slides (fonte):** [`slides.html`](slides.html) — 10 slides em HTML/CSS, sem dependências.
* **Slides (PDF entregue):** [`apresentacao.pdf`](apresentacao.pdf).

Para regerar o PDF depois de editar o HTML (Chrome, Edge ou Brave):

```bash
chrome --headless --no-pdf-header-footer \
  --print-to-pdf=docs/apresentacao/apresentacao.pdf docs/apresentacao/slides.html
```

## Roteiro (≈ 1 min por slide)

1. Capa — equipe e papéis
2. O sistema: API de biblioteca e regras de negócio
3. Arquitetura e tecnologias
4. Plano de GC — itens de configuração e baselines
5. Controle de mudanças — issues, PRs, CCB, ADRs
6. Versionamento e releases (SemVer, tags, CHANGELOG)
7. Pipeline no CircleCI — visão das três etapas
8. Etapa de commit — unidade, integração e cobertura
9. Etapa de aceitação — BDD + desempenho contra o container
10. **Lições aprendidas**

Sugestão de demonstração (se houver tempo no slide 7): abrir a execução do pipeline no
CircleCI e o `GET /health` do serviço implantado, mostrando o mesmo SHA de commit.

## Lições aprendidas

As lições do slide 10 são do grupo como um todo:

1. Começar pelo esqueleto que anda (pipeline completo já com o `/health`).
2. Testabilidade é decisão de arquitetura (relógio e política injetáveis).
3. O pipeline não deve depender da ferramenta (lógica em scripts e no Dockerfile).
4. Teste de aceitação precisa de dados isolados e não pode depender de fuso horário.
5. Dependências entre tarefas são o maior risco do cronograma.
6. Configuração também é código (finais de linha, variáveis de ambiente).
