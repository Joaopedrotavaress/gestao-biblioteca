# language: pt
Funcionalidade: Fila de reservas
  Como usuário da biblioteca
  Quero reservar um livro que está emprestado
  Para ser o próximo a pegá-lo, por ordem de chegada

  Contexto:
    Dado um livro cadastrado com 1 exemplar disponível

  Cenário: A fila é atendida por ordem de chegada (FIFO)
    Dado que outro usuário pegou o único exemplar
    E que "Bia" reservou o livro
    E que "Caio" reservou o livro
    Quando o exemplar é devolvido
    E "Caio" solicita o empréstimo do livro
    Então a resposta deve ter o código 409
    E o erro informado deve ser "livro_indisponivel"
    Quando "Bia" solicita o empréstimo do livro
    Então a resposta deve ter o código 201
    E a fila de reservas do livro deve conter apenas "Caio"

  Cenário: Livro com exemplar disponível não pode ser reservado
    Quando "Bia" solicita a reserva do livro
    Então a resposta deve ter o código 409
    E o erro informado deve ser "reserva_invalida"

  Cenário: Usuário não pode reservar o mesmo livro duas vezes
    Dado que outro usuário pegou o único exemplar
    E que "Bia" reservou o livro
    Quando "Bia" solicita a reserva do livro
    Então a resposta deve ter o código 409
    E o erro informado deve ser "reserva_invalida"

  Cenário: Reserva cancelada sai da fila
    Dado que outro usuário pegou o único exemplar
    E que "Bia" reservou o livro
    E que "Caio" reservou o livro
    Quando "Bia" cancela a reserva
    Então a resposta deve ter o código 200
    E a fila de reservas do livro deve conter apenas "Caio"
