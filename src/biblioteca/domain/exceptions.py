"""Exceções de negócio.

Todas herdam de :class:`DomainError`. A camada de API (issue #18) mapeia cada
tipo para um status HTTP (ex.: ``RecursoNaoEncontradoError`` -> 404,
``RegraDeNegocioError`` -> 409/422).

TODO(#14): revisar mensagens, adicionar códigos de erro estáveis e documentar
em ``docs/casos-de-uso.md`` quais casos de uso lançam cada exceção.
"""


class DomainError(Exception):
    """Erro base de domínio."""


class ValidacaoError(DomainError):
    """Dado inválido segundo regras do domínio."""


class ISBNInvalidoError(ValidacaoError):
    """ISBN com formato ou dígito verificador inválido."""


class EmailInvalidoError(ValidacaoError):
    """E-mail com formato inválido."""


class RecursoNaoEncontradoError(DomainError):
    """Entidade solicitada não existe."""


class RegraDeNegocioError(DomainError):
    """Operação viola uma regra de negócio."""


class LivroIndisponivelError(RegraDeNegocioError):
    """Não há exemplares disponíveis para empréstimo."""


class LimiteEmprestimosExcedidoError(RegraDeNegocioError):
    """Usuário atingiu o limite de empréstimos simultâneos."""


class UsuarioComPendenciaError(RegraDeNegocioError):
    """Usuário possui multa pendente ou está inativo."""


class EmprestimoJaDevolvidoError(RegraDeNegocioError):
    """Tentativa de devolver/renovar empréstimo já encerrado."""


class ReservaInvalidaError(RegraDeNegocioError):
    """Reserva não permitida (duplicada, livro disponível, etc.)."""


class DuplicidadeError(RegraDeNegocioError):
    """Recurso já cadastrado (ex.: ISBN ou e-mail repetido)."""
