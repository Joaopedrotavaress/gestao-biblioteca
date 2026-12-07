"""Repositório SQLAlchemy de empréstimos."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from biblioteca.domain.entities import Emprestimo, StatusEmprestimo
from biblioteca.domain.exceptions import RecursoNaoEncontradoError
from biblioteca.infra.models import EmprestimoModel


def _para_entidade(modelo: EmprestimoModel) -> Emprestimo:
    return Emprestimo(
        livro_id=modelo.livro_id,
        usuario_id=modelo.usuario_id,
        data_emprestimo=modelo.data_emprestimo,
        data_prevista_devolucao=modelo.data_prevista_devolucao,
        data_devolucao=modelo.data_devolucao,
        renovacoes=modelo.renovacoes,
        status=StatusEmprestimo(modelo.status),
        id=modelo.id,
    )


class SqlAlchemyEmprestimoRepository:
    """Implementa :class:`~biblioteca.repositories.interfaces.EmprestimoRepository`."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def adicionar(self, emprestimo: Emprestimo) -> Emprestimo:
        """Persiste o empréstimo."""
        modelo = EmprestimoModel(
            livro_id=emprestimo.livro_id,
            usuario_id=emprestimo.usuario_id,
            data_emprestimo=emprestimo.data_emprestimo,
            data_prevista_devolucao=emprestimo.data_prevista_devolucao,
            data_devolucao=emprestimo.data_devolucao,
            renovacoes=emprestimo.renovacoes,
            status=emprestimo.status.value,
        )
        self._session.add(modelo)
        self._session.flush()
        emprestimo.id = modelo.id
        return emprestimo

    def obter_por_id(self, emprestimo_id: int) -> Emprestimo | None:
        """Busca por id."""
        modelo = self._session.get(EmprestimoModel, emprestimo_id)
        return _para_entidade(modelo) if modelo else None

    def listar_ativos_por_usuario(self, usuario_id: int) -> list[Emprestimo]:
        """Empréstimos ainda não devolvidos do usuário."""
        consulta = (
            select(EmprestimoModel)
            .where(
                EmprestimoModel.usuario_id == usuario_id,
                EmprestimoModel.status == StatusEmprestimo.ATIVO.value,
            )
            .order_by(EmprestimoModel.id)
        )
        return [_para_entidade(m) for m in self._session.scalars(consulta)]

    def contar_ativos_por_usuario(self, usuario_id: int) -> int:
        """Quantidade de empréstimos ativos (para a regra de limite)."""
        consulta = (
            select(func.count())
            .select_from(EmprestimoModel)
            .where(
                EmprestimoModel.usuario_id == usuario_id,
                EmprestimoModel.status == StatusEmprestimo.ATIVO.value,
            )
        )
        return self._session.scalar(consulta) or 0

    def atualizar(self, emprestimo: Emprestimo) -> Emprestimo:
        """Atualiza (devolução/renovação)."""
        modelo = (
            self._session.get(EmprestimoModel, emprestimo.id) if emprestimo.id is not None else None
        )
        if modelo is None:
            raise RecursoNaoEncontradoError(f"Empréstimo {emprestimo.id} não encontrado")
        modelo.data_prevista_devolucao = emprestimo.data_prevista_devolucao
        modelo.data_devolucao = emprestimo.data_devolucao
        modelo.renovacoes = emprestimo.renovacoes
        modelo.status = emprestimo.status.value
        self._session.flush()
        return emprestimo
