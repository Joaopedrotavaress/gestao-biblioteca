"""Rotas de livros e autores."""

from fastapi import APIRouter, status

from biblioteca.api.dependencies import LivroServiceDep, ReservaServiceDep
from biblioteca.api.errors import RESPOSTAS_DE_ERRO
from biblioteca.api.schemas.emprestimo import ReservaRead
from biblioteca.api.schemas.livro import (
    AutorCreate,
    AutorRead,
    ExemplaresCreate,
    LivroCreate,
    LivroRead,
)

router = APIRouter(tags=["acervo"], responses=RESPOSTAS_DE_ERRO)


@router.post("/autores", response_model=AutorRead, status_code=status.HTTP_201_CREATED)
def criar_autor(dados: AutorCreate, service: LivroServiceDep) -> AutorRead:
    """Cadastra um autor."""
    return AutorRead.de_entidade(service.cadastrar_autor(dados.nome, dados.nacionalidade))


@router.post("/livros", response_model=LivroRead, status_code=status.HTTP_201_CREATED)
def criar_livro(dados: LivroCreate, service: LivroServiceDep) -> LivroRead:
    """Cadastra um livro (409 se ISBN duplicado, 422 se ISBN inválido)."""
    livro = service.cadastrar_livro(
        titulo=dados.titulo,
        isbn=dados.isbn,
        ano_publicacao=dados.ano_publicacao,
        autor_ids=dados.autor_ids,
        exemplares=dados.exemplares,
    )
    return LivroRead.de_entidade(livro)


@router.get("/livros", response_model=list[LivroRead])
def listar_livros(service: LivroServiceDep, disponiveis: bool = False) -> list[LivroRead]:
    """Lista o acervo; ``?disponiveis=true`` filtra os com exemplar disponível."""
    livros = service.listar(somente_disponiveis=disponiveis)
    return [LivroRead.de_entidade(livro) for livro in livros]


@router.get("/livros/{livro_id}", response_model=LivroRead)
def obter_livro(livro_id: int, service: LivroServiceDep) -> LivroRead:
    """Detalhe de um livro (404 se não existir)."""
    return LivroRead.de_entidade(service.obter(livro_id))


@router.post("/livros/{livro_id}/exemplares", response_model=LivroRead)
def adicionar_exemplares(
    livro_id: int, dados: ExemplaresCreate, service: LivroServiceDep
) -> LivroRead:
    """Acrescenta exemplares ao estoque de um livro."""
    return LivroRead.de_entidade(service.adicionar_exemplares(livro_id, dados.quantidade))


@router.get("/livros/{livro_id}/reservas", response_model=list[ReservaRead])
def listar_fila_de_reservas(
    livro_id: int, livros: LivroServiceDep, reservas: ReservaServiceDep
) -> list[ReservaRead]:
    """Fila de reservas ativas do livro, em ordem de chegada (FIFO)."""
    livros.obter(livro_id)
    return [ReservaRead.model_validate(r) for r in reservas.fila(livro_id)]
