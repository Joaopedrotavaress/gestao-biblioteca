"""Repositório SQLAlchemy de usuários."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from biblioteca.domain.entities import TipoUsuario, Usuario
from biblioteca.domain.exceptions import RecursoNaoEncontradoError
from biblioteca.domain.value_objects import Email
from biblioteca.infra.models import UsuarioModel


def _para_entidade(modelo: UsuarioModel) -> Usuario:
    return Usuario(
        nome=modelo.nome,
        email=Email(modelo.email),
        tipo=TipoUsuario(modelo.tipo),
        ativo=modelo.ativo,
        id=modelo.id,
    )


class SqlAlchemyUsuarioRepository:
    """Implementa :class:`~biblioteca.repositories.interfaces.UsuarioRepository`."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def adicionar(self, usuario: Usuario) -> Usuario:
        """Persiste o usuário e retorna-o com ``id`` preenchido."""
        modelo = UsuarioModel(
            nome=usuario.nome,
            email=usuario.email.valor,
            tipo=usuario.tipo.value,
            ativo=usuario.ativo,
        )
        self._session.add(modelo)
        self._session.flush()
        usuario.id = modelo.id
        return usuario

    def obter_por_id(self, usuario_id: int) -> Usuario | None:
        """Busca por id."""
        modelo = self._session.get(UsuarioModel, usuario_id)
        return _para_entidade(modelo) if modelo else None

    def obter_por_email(self, email: str) -> Usuario | None:
        """Busca pelo e-mail normalizado."""
        modelo = self._session.scalar(select(UsuarioModel).where(UsuarioModel.email == email))
        return _para_entidade(modelo) if modelo else None

    def listar(self) -> list[Usuario]:
        """Lista todos os usuários."""
        modelos = self._session.scalars(select(UsuarioModel).order_by(UsuarioModel.id))
        return [_para_entidade(m) for m in modelos]

    def atualizar(self, usuario: Usuario) -> Usuario:
        """Atualiza os dados do usuário."""
        modelo = self._session.get(UsuarioModel, usuario.id) if usuario.id is not None else None
        if modelo is None:
            raise RecursoNaoEncontradoError(f"Usuário {usuario.id} não encontrado")
        modelo.nome = usuario.nome
        modelo.email = usuario.email.valor
        modelo.tipo = usuario.tipo.value
        modelo.ativo = usuario.ativo
        self._session.flush()
        return usuario
