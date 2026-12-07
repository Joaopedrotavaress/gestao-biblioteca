# language: pt
Funcionalidade: Empréstimo e devolução de livros
  Como usuário da biblioteca
  Quero pegar livros emprestados e devolvê-los
  Para ler sem precisar comprá-los

  Regras: prazo de 14 dias para alunos; multa de R$ 1,00 por dia de atraso,
  limitada a R$ 50,00; quem tem multa pendente não pega livros emprestados.

  Contexto:
    Dado um livro cadastrado com 1 exemplar disponível
    E um usuário aluno ativo sem pendências

  Cenário: Usuário pega livro emprestado
    Quando o usuário solicita o empréstimo do livro
    Então o empréstimo deve ser registrado com prazo de 14 dias
    E o livro deve ficar sem exemplares disponíveis

  Cenário: Livro indisponível não pode ser emprestado
    Dado que outro usuário pegou o único exemplar
    Quando o usuário solicita o empréstimo do livro
    Então a resposta deve ter o código 409
    E o erro informado deve ser "livro_indisponivel"

  Cenário: Devolução dentro do prazo não gera multa
    Dado que o usuário pegou o livro emprestado há 14 dias
    Quando o usuário devolve o livro
    Então a resposta deve ter o código 200
    E nenhuma multa deve ser gerada
    E o livro deve voltar a ter 1 exemplar disponível

  Cenário: Devolução com atraso gera multa
    Dado que o usuário pegou o livro emprestado há 20 dias
    Quando o usuário devolve o livro
    Então deve ser gerada uma multa de "6.00"
    E o usuário não pode fazer novos empréstimos até pagar a multa

  Cenário: Pagamento da multa libera novos empréstimos
    Dado que o usuário pegou o livro emprestado há 20 dias
    E que o usuário devolveu o livro
    Quando o usuário paga a multa
    Então a resposta deve ter o código 200
    E o usuário pode fazer um novo empréstimo

  Esquema do Cenário: Multa proporcional ao atraso e limitada ao teto
    Dado que o usuário pegou o livro emprestado há <dias> dias
    Quando o usuário devolve o livro
    Então deve ser gerada uma multa de "<multa>"

    Exemplos:
      | dias | multa |
      | 15   | 1.00  |
      | 44   | 30.00 |
      | 64   | 50.00 |
      | 200  | 50.00 |
