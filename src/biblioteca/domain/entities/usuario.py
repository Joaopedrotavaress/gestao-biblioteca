"""Entidade Usuário da biblioteca."""

from dataclasses import dataclass
from enum import StrEnum

from biblioteca.domain.value_objects import Email


class TipoUsuario(StrEnum):
    """Categoria do usuário — influencia limite e prazo de empréstimo."""

    ALUNO = "aluno"
    PROFESSOR = "professor"


@dataclass(slots=True)
class Usuario:
    """Pessoa habilitada a pegar livros emprestados."""

    nome: str
    email: Email
    tipo: TipoUsuario = TipoUsuario.ALUNO
    ativo: bool = True
    id: int | None = None

    def limite_emprestimos(self, limite_base: int) -> int:
        """Limite de empréstimos simultâneos (professor: dobro do limite base)."""
        # TODO(#11)
        raise NotImplementedError

    def prazo_dias(self, prazo_base: int) -> int:
        """Prazo de devolução em dias (professor: dobro do prazo base)."""
        # TODO(#11)
        raise NotImplementedError

    def desativar(self) -> None:
        """Marca o usuário como inativo (não pode mais pegar emprestado)."""
        # TODO(#11)
        raise NotImplementedError
