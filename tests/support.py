"""Utilitários compartilhados pelas suítes: dados únicos, relógio fixo e repositórios fake.

Os repositórios em memória implementam os Protocols de
``biblioteca.repositories.interfaces`` e guardam **cópias** das entidades,
como um banco faria: um serviço que altera uma entidade e esquece de chamar
``atualizar`` é flagrado pelos testes de unidade.
"""

import copy
import itertools
import uuid
from datetime import date, timedelta
from typing import Any

from biblioteca.domain.entities import Autor, Emprestimo, Livro, Multa, Reserva, Usuario
from biblioteca.domain.exceptions import RecursoNaoEncontradoError
from biblioteca.domain.value_objects import ISBN

_sequencia_isbn = itertools.count(uuid.uuid4().int % 100_000_000)


def gerar_isbn(*, com_hifens: bool = False) -> str:
    """ISBN-13 válido e único nesta execução (prefixo 978-65, do Brasil)."""
    doze = f"97865{next(_sequencia_isbn) % 10_000_000:07d}"
    isbn = doze + str(ISBN.calcular_digito_verificador(doze))
    if com_hifens:
        return f"{isbn[:3]}-{isbn[3:5]}-{isbn[5:9]}-{isbn[9:12]}-{isbn[12]}"
    return isbn


def gerar_email(prefixo: str = "usuario") -> str:
    """E-mail único (o container dos testes de aceitação é compartilhado)."""
    return f"{prefixo}.{uuid.uuid4().hex[:12]}@exemplo.com"


class RelogioFixo:
    """Relógio controlável: ``relogio()`` devolve a data atual simulada."""

    def __init__(self, hoje: date) -> None:
        self.hoje = hoje

    def __call__(self) -> date:
        return self.hoje

    def avancar(self, dias: int) -> None:
        """Avança (ou recua, se negativo) a data simulada."""
        self.hoje += timedelta(days=dias)


class _RepositorioEmMemoria:
    """Armazenamento em dicionário com ids sequenciais."""

    def __init__(self) -> None:
        self._itens: dict[int, Any] = {}
        self._ids = itertools.count(1)

    def adicionar(self, entidade: Any) -> Any:
        entidade.id = next(self._ids)
        self._itens[entidade.id] = copy.deepcopy(entidade)
        return entidade

    def obter_por_id(self, entidade_id: int) -> Any:
        return copy.deepcopy(self._itens.get(entidade_id))

    def atualizar(self, entidade: Any) -> Any:
        if entidade.id not in self._itens:
            raise RecursoNaoEncontradoError(f"id {entidade.id} não encontrado")
        self._itens[entidade.id] = copy.deepcopy(entidade)
        return entidade

    def _todos(self) -> list[Any]:
        return [copy.deepcopy(item) for item in self._itens.values()]


class AutorRepositoryFake(_RepositorioEmMemoria):
    """``AutorRepository`` em memória."""

    def listar(self) -> list[Autor]:
        return self._todos()


class LivroRepositoryFake(_RepositorioEmMemoria):
    """``LivroRepository`` em memória."""

    def obter_por_isbn(self, isbn: str) -> Livro | None:
        return next((livro for livro in self._todos() if livro.isbn.valor == isbn), None)

    def listar(self, *, somente_disponiveis: bool = False) -> list[Livro]:
        return [
            livro
            for livro in self._todos()
            if not somente_disponiveis or livro.exemplares_disponiveis > 0
        ]

    def remover(self, livro_id: int) -> None:
        if livro_id not in self._itens:
            raise RecursoNaoEncontradoError(f"Livro {livro_id} não encontrado")
        del self._itens[livro_id]


class UsuarioRepositoryFake(_RepositorioEmMemoria):
    """``UsuarioRepository`` em memória."""

    def obter_por_email(self, email: str) -> Usuario | None:
        return next((u for u in self._todos() if u.email.valor == email), None)

    def listar(self) -> list[Usuario]:
        return self._todos()


class EmprestimoRepositoryFake(_RepositorioEmMemoria):
    """``EmprestimoRepository`` em memória."""

    def listar_ativos_por_usuario(self, usuario_id: int) -> list[Emprestimo]:
        return [e for e in self._todos() if e.usuario_id == usuario_id and e.esta_ativo()]

    def contar_ativos_por_usuario(self, usuario_id: int) -> int:
        return len(self.listar_ativos_por_usuario(usuario_id))


class ReservaRepositoryFake(_RepositorioEmMemoria):
    """``ReservaRepository`` em memória."""

    def listar_ativas_por_livro(self, livro_id: int) -> list[Reserva]:
        return [r for r in self._todos() if r.livro_id == livro_id and r.esta_ativa()]


class MultaRepositoryFake(_RepositorioEmMemoria):
    """``MultaRepository`` em memória."""

    def listar_por_usuario(self, usuario_id: int) -> list[Multa]:
        return [m for m in self._todos() if m.usuario_id == usuario_id]

    def listar_pendentes_por_usuario(self, usuario_id: int) -> list[Multa]:
        return [m for m in self.listar_por_usuario(usuario_id) if not m.esta_paga()]
