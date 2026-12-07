# language: pt
Funcionalidade: Cadastro de livros e usuários
  Como bibliotecário
  Quero que o cadastro rejeite dados inválidos ou repetidos
  Para manter o acervo e a base de usuários consistentes

  Esquema do Cenário: ISBN inválido é rejeitado
    Quando eu cadastro um livro com o ISBN "<isbn>"
    Então a resposta deve ter o código 422
    E o erro informado deve ser "isbn_invalido"

    Exemplos:
      | isbn              | motivo                    |
      | 978-85-359-1484-0 | dígito verificador errado |
      | 12345             | menos de 13 dígitos       |
      | 97885359148499    | mais de 13 dígitos        |
      | 978853591484X     | caractere não numérico    |

  Cenário: ISBN com hífens é aceito e normalizado
    Quando eu cadastro um livro com um ISBN válido formatado com hífens
    Então a resposta deve ter o código 201
    E o ISBN deve ser armazenado apenas com dígitos

  Cenário: ISBN duplicado é rejeitado
    Dado um livro cadastrado com 1 exemplar disponível
    Quando eu cadastro outro livro com o mesmo ISBN
    Então a resposta deve ter o código 409
    E o erro informado deve ser "duplicidade"

  Cenário: E-mail duplicado é rejeitado
    Dado um usuário aluno ativo sem pendências
    Quando eu cadastro outro usuário com o mesmo e-mail
    Então a resposta deve ter o código 409
    E o erro informado deve ser "duplicidade"

  Cenário: E-mail inválido é rejeitado
    Quando eu cadastro um usuário com o e-mail "ana-sem-arroba"
    Então a resposta deve ter o código 422
    E o erro informado deve ser "email_invalido"
