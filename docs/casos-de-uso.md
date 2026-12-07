# Casos de uso e regras de negócio

Cada caso de uso é um método de um serviço em `src/biblioteca/services/`. A API converte
as exceções de domínio em respostas `{"codigo": "...", "mensagem": "..."}`:

| Família de exceção | HTTP |
|---|---|
| `RecursoNaoEncontradoError` | 404 |
| `ValidacaoError` (`ISBNInvalidoError`, `EmailInvalidoError`) | 422 |
| `RegraDeNegocioError` (demais) | 409 |

## Parâmetros (configuráveis por variável de ambiente)

| Regra | Padrão | Variável |
|---|---|---|
| Prazo de empréstimo (aluno) | 14 dias | `PRAZO_EMPRESTIMO_DIAS` |
| Limite de empréstimos simultâneos (aluno) | 3 | `LIMITE_EMPRESTIMOS_POR_USUARIO` |
| Multa por dia de atraso | R$ 1,00 | `MULTA_DIARIA` |
| Teto da multa | R$ 50,00 | `MULTA_MAXIMA` |
| Renovações por empréstimo | 1 | `MAX_RENOVACOES` |

Professores têm o **dobro** do prazo e do limite.

## Acervo — `LivroService`

| Caso de uso | Rota | Regras | Erros (`codigo`) |
|---|---|---|---|
| Cadastrar autor | `POST /autores` | nome obrigatório | `dado_invalido` |
| Cadastrar livro | `POST /livros` | ISBN-13 válido e único; autores existentes; ≥ 1 exemplar; ano não futuro | `isbn_invalido`, `duplicidade`, `recurso_nao_encontrado`, `dado_invalido` |
| Consultar livro | `GET /livros/{id}` | — | `recurso_nao_encontrado` |
| Listar acervo | `GET /livros?disponiveis=true` | filtro opcional por disponibilidade | — |
| Adicionar exemplares | `POST /livros/{id}/exemplares` | quantidade ≥ 1 | `recurso_nao_encontrado`, `dado_invalido` |

## Usuários — `UsuarioService`

| Caso de uso | Rota | Regras | Erros |
|---|---|---|---|
| Cadastrar usuário | `POST /usuarios` | e-mail válido e único (sem diferenciar maiúsculas) | `email_invalido`, `duplicidade`, `dado_invalido` |
| Consultar / listar | `GET /usuarios`, `GET /usuarios/{id}` | — | `recurso_nao_encontrado` |
| Desativar usuário | `POST /usuarios/{id}/desativacao` | não pode ter empréstimo ativo | `usuario_com_pendencia` |

## Empréstimos — `EmprestimoService`

| Caso de uso | Rota | Regras (na ordem em que são verificadas) | Erros |
|---|---|---|---|
| Emprestar | `POST /emprestimos` | 1. usuário existe e está ativo; 2. sem multa pendente; 3. abaixo do limite; 4. livro com exemplar disponível; 5. se há fila de reservas, só o primeiro da fila; 6. prevista = hoje + prazo | `recurso_nao_encontrado`, `usuario_com_pendencia`, `limite_emprestimos_excedido`, `livro_indisponivel` |
| Devolver | `POST /emprestimos/{id}/devolucao` | devolve o exemplar ao estoque; gera multa se houver atraso | `recurso_nao_encontrado`, `emprestimo_ja_devolvido` |
| Renovar | `POST /emprestimos/{id}/renovacao` | não atrasado; sem fila de reservas; abaixo do máximo de renovações | `renovacao_nao_permitida`, `emprestimo_ja_devolvido` |
| Listar ativos | `GET /usuarios/{id}/emprestimos` | — | `recurso_nao_encontrado` |

## Multas — `MultaService`

`valor = min(dias de atraso × multa diária, teto)`. O último dia do prazo ainda está em dia.

| Caso de uso | Rota | Erros |
|---|---|---|
| Listar multas do usuário | `GET /usuarios/{id}/multas` | `recurso_nao_encontrado` |
| Pagar multa | `POST /multas/{id}/pagamento` | `recurso_nao_encontrado`, `multa_ja_paga` |

## Reservas — `ReservaService`

Fila **FIFO** por livro. Quando o exemplar é devolvido, ele fica reservado ao primeiro
da fila; ao pegá-lo emprestado, a reserva passa a `atendida`.

| Caso de uso | Rota | Regras | Erros |
|---|---|---|---|
| Reservar | `POST /reservas` | só livro **sem** exemplar disponível; uma reserva ativa por usuário e livro; usuário ativo | `reserva_invalida`, `usuario_com_pendencia`, `recurso_nao_encontrado` |
| Cancelar | `DELETE /reservas/{id}` | só reserva ativa | `reserva_invalida`, `recurso_nao_encontrado` |
| Consultar fila | `GET /livros/{id}/reservas` | ordem de chegada | `recurso_nao_encontrado` |

## Relógio simulado (somente teste)

Com `PERMITIR_DATA_SIMULADA=true`, a API aceita o cabeçalho `X-Data-Simulada: AAAA-MM-DD`
e trata essa data como "hoje" naquela requisição. É assim que os testes de aceitação
simulam um empréstimo feito há 20 dias sem esperar 20 dias. Em produção a variável não é
definida e o cabeçalho é recusado com **403** (`data_simulada_desabilitada`).
