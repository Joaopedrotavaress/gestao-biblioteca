"""Testes de unidade dos serviços de cadastro (acervo e usuários) com repositórios fake."""

from collections.abc import Callable

import pytest

from biblioteca.domain.entities import Livro, TipoUsuario, Usuario
from biblioteca.domain.exceptions import (
    DuplicidadeError,
    EmailInvalidoError,
    ISBNInvalidoError,
    RecursoNaoEncontradoError,
    UsuarioComPendenciaError,
    ValidacaoError,
)
from biblioteca.services.emprestimo_service import EmprestimoService
from biblioteca.services.livro_service import LivroService
from biblioteca.services.usuario_service import UsuarioService

ISBN_VALIDO = "978-85-359-1484-9"


class TestLivroService:
    def test_cadastra_autor(self, livro_service: LivroService) -> None:
        autor = livro_service.cadastrar_autor("  Machado de Assis ", "Brasil")

        assert autor.id is not None
        assert autor.nome == "Machado de Assis"

    def test_autor_sem_nome_e_invalido(self, livro_service: LivroService) -> None:
        with pytest.raises(ValidacaoError):
            livro_service.cadastrar_autor("   ")

    def test_cadastra_livro_com_autores_e_estoque(self, livro_service: LivroService) -> None:
        autor = livro_service.cadastrar_autor("Machado de Assis")

        livro = livro_service.cadastrar_livro("Dom Casmurro", ISBN_VALIDO, 1899, [autor.id], 3)

        assert livro.id is not None
        assert livro.isbn.valor == "9788535914849"
        assert (livro.exemplares_total, livro.exemplares_disponiveis) == (3, 3)
        assert [a.nome for a in livro.autores] == ["Machado de Assis"]
        assert livro_service.obter(livro.id) == livro

    def test_isbn_duplicado_mesmo_com_formatacao_diferente(
        self, livro_service: LivroService
    ) -> None:
        livro_service.cadastrar_livro("Dom Casmurro", ISBN_VALIDO, 1899, [])

        with pytest.raises(DuplicidadeError):
            livro_service.cadastrar_livro("Outra edição", "9788535914849", 2001, [])

    def test_isbn_invalido(self, livro_service: LivroService) -> None:
        with pytest.raises(ISBNInvalidoError):
            livro_service.cadastrar_livro("Dom Casmurro", "978-85-359-1484-0", 1899, [])

    def test_autor_inexistente(self, livro_service: LivroService) -> None:
        with pytest.raises(RecursoNaoEncontradoError):
            livro_service.cadastrar_livro("Dom Casmurro", ISBN_VALIDO, 1899, [999])

    def test_ano_futuro_e_invalido(self, livro_service: LivroService) -> None:
        # o relógio fixo está em 2026
        with pytest.raises(ValidacaoError):
            livro_service.cadastrar_livro("Do futuro", ISBN_VALIDO, 2027, [])

    @pytest.mark.parametrize(("titulo", "exemplares"), [("  ", 1), ("Dom Casmurro", 0)])
    def test_titulo_e_exemplares_obrigatorios(
        self, livro_service: LivroService, titulo: str, exemplares: int
    ) -> None:
        with pytest.raises(ValidacaoError):
            livro_service.cadastrar_livro(titulo, ISBN_VALIDO, 1899, [], exemplares)

    def test_obter_inexistente(self, livro_service: LivroService) -> None:
        with pytest.raises(RecursoNaoEncontradoError):
            livro_service.obter(1)

    def test_lista_somente_disponiveis(
        self,
        livro_service: LivroService,
        emprestimo_service: EmprestimoService,
        livro_factory: Callable[..., Livro],
        usuario_factory: Callable[..., Usuario],
    ) -> None:
        emprestado = livro_factory("Emprestado")
        livre = livro_factory("Livre")
        emprestimo_service.emprestar(usuario_factory().id, emprestado.id)

        assert len(livro_service.listar()) == 2
        assert [x.id for x in livro_service.listar(somente_disponiveis=True)] == [livre.id]

    def test_adicionar_exemplares_persiste(
        self, livro_service: LivroService, livro_factory: Callable[..., Livro]
    ) -> None:
        livro = livro_factory(exemplares=1)

        livro_service.adicionar_exemplares(livro.id, 2)

        assert livro_service.obter(livro.id).exemplares_total == 3


class TestUsuarioService:
    def test_cadastra_com_email_normalizado(self, usuario_service: UsuarioService) -> None:
        usuario = usuario_service.cadastrar("Ana", "ANA@Exemplo.com", TipoUsuario.PROFESSOR)

        assert usuario.id is not None
        assert usuario.email.valor == "ana@exemplo.com"
        assert usuario.tipo is TipoUsuario.PROFESSOR
        assert usuario.ativo

    def test_email_duplicado_ignora_maiusculas(self, usuario_service: UsuarioService) -> None:
        usuario_service.cadastrar("Ana", "ana@exemplo.com")

        with pytest.raises(DuplicidadeError):
            usuario_service.cadastrar("Outra Ana", "ANA@exemplo.com")

    def test_email_invalido(self, usuario_service: UsuarioService) -> None:
        with pytest.raises(EmailInvalidoError):
            usuario_service.cadastrar("Ana", "ana-sem-arroba")

    def test_nome_obrigatorio(self, usuario_service: UsuarioService) -> None:
        with pytest.raises(ValidacaoError):
            usuario_service.cadastrar(" ", "ana@exemplo.com")

    def test_obter_e_listar(
        self, usuario_service: UsuarioService, usuario_factory: Callable[..., Usuario]
    ) -> None:
        ana = usuario_factory("Ana")
        usuario_factory("Bia")

        assert usuario_service.obter(ana.id).nome == "Ana"
        assert [u.nome for u in usuario_service.listar()] == ["Ana", "Bia"]
        with pytest.raises(RecursoNaoEncontradoError):
            usuario_service.obter(999)

    def test_desativar(
        self, usuario_service: UsuarioService, usuario_factory: Callable[..., Usuario]
    ) -> None:
        usuario = usuario_factory()

        usuario_service.desativar(usuario.id)

        assert usuario_service.obter(usuario.id).ativo is False

    def test_nao_desativa_com_emprestimo_ativo(
        self,
        usuario_service: UsuarioService,
        emprestimo_service: EmprestimoService,
        livro_factory: Callable[..., Livro],
        usuario_factory: Callable[..., Usuario],
    ) -> None:
        usuario = usuario_factory()
        emprestimo_service.emprestar(usuario.id, livro_factory().id)

        with pytest.raises(UsuarioComPendenciaError):
            usuario_service.desativar(usuario.id)
