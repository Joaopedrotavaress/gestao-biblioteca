# language: pt
# TODO(#23): detalhar os cenários e remover a tag @pendente quando a API estiver pronta.
# TODO(#24): implementar os passos em tests/acceptance/steps/.
@pendente
Funcionalidade: Empréstimo e devolução de livros
  Como usuário da biblioteca
  Quero pegar livros emprestados e devolvê-los
  Para ler sem precisar comprá-los

  Contexto:
    Dado um livro cadastrado com 1 exemplar disponível
    E um usuário aluno ativo sem pendências

  Cenário: Usuário pega livro emprestado
    Quando o usuário solicita o empréstimo do livro
    Então o empréstimo deve ser registrado com prazo de 14 dias
    E o livro deve ficar sem exemplares disponíveis

  Cenário: Devolução com atraso gera multa
    Dado que o usuário pegou o livro emprestado há 20 dias
    Quando o usuário devolve o livro
    Então deve ser gerada uma multa de "6.00"
    E o usuário não pode fazer novos empréstimos até pagar a multa

  Cenário: Livro indisponível não pode ser emprestado
    Dado que outro usuário pegou o único exemplar
    Quando o usuário solicita o empréstimo do livro
    Então a resposta deve ter o código 409
