# language: pt
Funcionalidade: Limite de empréstimos e renovação
  Como biblioteca
  Quero limitar os empréstimos simultâneos e as renovações
  Para que o acervo circule entre todos os usuários

  Esquema do Cenário: Limite de empréstimos simultâneos por tipo de usuário
    Dado um usuário <tipo> ativo sem pendências
    E que o usuário já tem <limite> empréstimos ativos
    Quando o usuário solicita o empréstimo de mais um livro
    Então a resposta deve ter o código 409
    E o erro informado deve ser "limite_emprestimos_excedido"

    Exemplos:
      | tipo      | limite |
      | aluno     | 3      |
      | professor | 6      |

  Cenário: Renovação estende o prazo uma única vez
    Dado um livro cadastrado com 1 exemplar disponível
    E um usuário aluno ativo sem pendências
    E que o usuário pegou o livro emprestado
    Quando o usuário renova o empréstimo
    Então a resposta deve ter o código 200
    E a nova data prevista de devolução deve ser 28 dias após o empréstimo
    Quando o usuário renova o empréstimo
    Então a resposta deve ter o código 409
    E o erro informado deve ser "renovacao_nao_permitida"

  Cenário: Livro com fila de reservas não pode ser renovado
    Dado um livro cadastrado com 1 exemplar disponível
    E um usuário aluno ativo sem pendências
    E que o usuário pegou o livro emprestado
    E que "Bia" reservou o livro
    Quando o usuário renova o empréstimo
    Então a resposta deve ter o código 409
    E o erro informado deve ser "renovacao_nao_permitida"
