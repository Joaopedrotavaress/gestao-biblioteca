# language: pt
Funcionalidade: Disponibilidade do serviço
  Como equipe de operação
  Quero verificar a saúde da API
  Para saber se a versão implantada está no ar e com banco acessível

  Cenário: API implantada responde à verificação de saúde
    Dado que a API da biblioteca está em execução
    Quando eu consulto o endpoint de saúde
    Então a resposta deve ter o código 200
    E o status informado deve ser "ok"
    E o banco de dados deve estar "ok"
