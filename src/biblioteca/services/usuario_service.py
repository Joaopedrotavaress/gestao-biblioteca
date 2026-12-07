"""Casos de uso de usuários."""

from biblioteca.domain.entities import TipoUsuario, Usuario
from biblioteca.domain.exceptions import (
    DuplicidadeError,
    RecursoNaoEncontradoError,
    UsuarioComPendenciaError,
    ValidacaoError,
)
from biblioteca.domain.value_objects import Email
from biblioteca.repositories.interfaces import EmprestimoRepository, UsuarioRepository


class UsuarioService:
    """Cadastro e manutenção de usuários."""

    def __init__(
        self,
        usuarios: UsuarioRepository,
        emprestimos: EmprestimoRepository | None = None,
    ) -> None:
        self._usuarios = usuarios
        self._emprestimos = emprestimos

    def cadastrar(self, nome: str, email: str, tipo: TipoUsuario = TipoUsuario.ALUNO) -> Usuario:
        """Cadastra usuário com e-mail válido e único (``DuplicidadeError``)."""
        nome = nome.strip()
        if not nome:
            raise ValidacaoError("O nome do usuário é obrigatório")
        email_vo = Email(email)
        if self._usuarios.obter_por_email(email_vo.valor) is not None:
            raise DuplicidadeError(f"Já existe um usuário com o e-mail {email_vo}")
        return self._usuarios.adicionar(Usuario(nome=nome, email=email_vo, tipo=tipo))

    def obter(self, usuario_id: int) -> Usuario:
        """Retorna o usuário ou levanta ``RecursoNaoEncontradoError``."""
        usuario = self._usuarios.obter_por_id(usuario_id)
        if usuario is None:
            raise RecursoNaoEncontradoError(f"Usuário {usuario_id} não encontrado")
        return usuario

    def listar(self) -> list[Usuario]:
        """Lista os usuários."""
        return self._usuarios.listar()

    def desativar(self, usuario_id: int) -> Usuario:
        """Desativa o usuário (não pode ter empréstimos ativos)."""
        usuario = self.obter(usuario_id)
        if self._emprestimos is not None and self._emprestimos.contar_ativos_por_usuario(
            usuario_id
        ):
            raise UsuarioComPendenciaError("Usuário com empréstimos ativos não pode ser desativado")
        usuario.desativar()
        return self._usuarios.atualizar(usuario)
