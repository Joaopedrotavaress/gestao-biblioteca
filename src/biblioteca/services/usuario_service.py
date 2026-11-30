"""Casos de uso de usuários."""

from biblioteca.domain.entities import TipoUsuario, Usuario
from biblioteca.repositories.interfaces import UsuarioRepository


class UsuarioService:
    """Cadastro e manutenção de usuários."""

    def __init__(self, usuarios: UsuarioRepository) -> None:
        self._usuarios = usuarios

    def cadastrar(self, nome: str, email: str, tipo: TipoUsuario = TipoUsuario.ALUNO) -> Usuario:
        """Cadastra usuário com e-mail válido e único (``DuplicidadeError``)."""
        # TODO(#14)
        raise NotImplementedError

    def obter(self, usuario_id: int) -> Usuario:
        """Retorna o usuário ou levanta ``RecursoNaoEncontradoError``."""
        # TODO(#14)
        raise NotImplementedError

    def listar(self) -> list[Usuario]:
        """Lista os usuários."""
        # TODO(#14)
        raise NotImplementedError

    def desativar(self, usuario_id: int) -> Usuario:
        """Desativa o usuário (não pode ter empréstimos ativos)."""
        # TODO(#14)
        raise NotImplementedError
