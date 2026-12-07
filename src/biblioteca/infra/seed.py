"""Dados de demonstração (``SEED_DEMO=true``), inseridos apenas em banco vazio."""

from sqlalchemy.orm import Session, sessionmaker

from biblioteca.domain.entities import TipoUsuario
from biblioteca.infra.database import session_scope
from biblioteca.repositories.sqlalchemy.livro_repository import (
    SqlAlchemyAutorRepository,
    SqlAlchemyLivroRepository,
)
from biblioteca.repositories.sqlalchemy.usuario_repository import SqlAlchemyUsuarioRepository
from biblioteca.services.livro_service import LivroService
from biblioteca.services.usuario_service import UsuarioService

_ACERVO = [
    ("Machado de Assis", "Brasil", "Dom Casmurro", "978-85-359-1484-9", 1899, 2),
    ("Clarice Lispector", "Brasil", "A Hora da Estrela", "978-85-325-0812-6", 1977, 1),
    ("Jorge Amado", "Brasil", "Capitães da Areia", "978-85-359-1169-5", 1937, 3),
]
_USUARIOS = [
    ("Ana Souza", "ana@exemplo.com", TipoUsuario.ALUNO),
    ("Carlos Lima", "carlos@exemplo.com", TipoUsuario.PROFESSOR),
]


def popular_dados_demo(factory: sessionmaker[Session]) -> bool:
    """Insere autores, livros e usuários de exemplo. Retorna ``False`` se já havia dados."""
    inseriu = False
    for session in session_scope(factory):
        livros = LivroService(
            SqlAlchemyLivroRepository(session), SqlAlchemyAutorRepository(session)
        )
        usuarios = UsuarioService(SqlAlchemyUsuarioRepository(session))
        if livros.listar() or usuarios.listar():
            continue
        for autor_nome, nacionalidade, titulo, isbn, ano, exemplares in _ACERVO:
            autor = livros.cadastrar_autor(autor_nome, nacionalidade)
            assert autor.id is not None
            livros.cadastrar_livro(titulo, isbn, ano, [autor.id], exemplares)
        for nome, email, tipo in _USUARIOS:
            usuarios.cadastrar(nome, email, tipo)
        inseriu = True
    return inseriu
