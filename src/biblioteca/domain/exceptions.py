"""Exceções de negócio.

Todas herdam de :class:`DomainError` e carregam um ``codigo`` estável, usado
pela API no corpo das respostas de erro (``{"codigo": ..., "mensagem": ...}``).
A camada de API mapeia cada família para um status HTTP:

* :class:`RecursoNaoEncontradoError` -> 404
* :class:`ValidacaoError` -> 422
* :class:`RegraDeNegocioError` -> 409

Os casos de uso que lançam cada exceção estão em ``docs/casos-de-uso.md``.
"""

from typing import ClassVar


class DomainError(Exception):
    """Erro base de domínio."""

    codigo: ClassVar[str] = "erro_de_dominio"

    @property
    def mensagem(self) -> str:
        """Mensagem legível (o texto passado ao construtor ou a docstring da classe)."""
        return str(self) or (self.__doc__ or "").strip()


class ValidacaoError(DomainError):
    """Dado inválido segundo regras do domínio."""

    codigo = "dado_invalido"


class ISBNInvalidoError(ValidacaoError):
    """ISBN com formato ou dígito verificador inválido."""

    codigo = "isbn_invalido"


class EmailInvalidoError(ValidacaoError):
    """E-mail com formato inválido."""

    codigo = "email_invalido"


class RecursoNaoEncontradoError(DomainError):
    """Entidade solicitada não existe."""

    codigo = "recurso_nao_encontrado"


class RegraDeNegocioError(DomainError):
    """Operação viola uma regra de negócio."""

    codigo = "regra_de_negocio"


class LivroIndisponivelError(RegraDeNegocioError):
    """Não há exemplares disponíveis para empréstimo."""

    codigo = "livro_indisponivel"


class LimiteEmprestimosExcedidoError(RegraDeNegocioError):
    """Usuário atingiu o limite de empréstimos simultâneos."""

    codigo = "limite_emprestimos_excedido"


class UsuarioComPendenciaError(RegraDeNegocioError):
    """Usuário possui multa pendente ou está inativo."""

    codigo = "usuario_com_pendencia"


class EmprestimoJaDevolvidoError(RegraDeNegocioError):
    """Tentativa de devolver/renovar empréstimo já encerrado."""

    codigo = "emprestimo_ja_devolvido"


class RenovacaoNaoPermitidaError(RegraDeNegocioError):
    """Renovação negada (atraso, fila de reservas ou máximo de renovações)."""

    codigo = "renovacao_nao_permitida"


class MultaJaPagaError(RegraDeNegocioError):
    """Tentativa de pagar uma multa já quitada."""

    codigo = "multa_ja_paga"


class ReservaInvalidaError(RegraDeNegocioError):
    """Reserva não permitida (duplicada, livro disponível, etc.)."""

    codigo = "reserva_invalida"


class DuplicidadeError(RegraDeNegocioError):
    """Recurso já cadastrado (ex.: ISBN ou e-mail repetido)."""

    codigo = "duplicidade"
