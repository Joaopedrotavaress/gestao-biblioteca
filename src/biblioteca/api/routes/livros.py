"""Rotas de livros e autores."""

from fastapi import APIRouter, status

from biblioteca.api.dependencies import LivroServiceDep
from biblioteca.api.schemas.livro import AutorCreate, AutorRead, LivroCreate, LivroRead

router = APIRouter(tags=["acervo"])


@router.post("/autores", response_model=AutorRead, status_code=status.HTTP_201_CREATED)
def criar_autor(dados: AutorCreate, service: LivroServiceDep) -> AutorRead:
    """Cadastra um autor."""
    # TODO(#17)
    raise NotImplementedError


@router.post("/livros", response_model=LivroRead, status_code=status.HTTP_201_CREATED)
def criar_livro(dados: LivroCreate, service: LivroServiceDep) -> LivroRead:
    """Cadastra um livro (409 se ISBN duplicado, 422 se ISBN inválido)."""
    # TODO(#17)
    raise NotImplementedError


@router.get("/livros", response_model=list[LivroRead])
def listar_livros(service: LivroServiceDep, disponiveis: bool = False) -> list[LivroRead]:
    """Lista o acervo; ``?disponiveis=true`` filtra os com exemplar disponível."""
    # TODO(#17)
    raise NotImplementedError


@router.get("/livros/{livro_id}", response_model=LivroRead)
def obter_livro(livro_id: int, service: LivroServiceDep) -> LivroRead:
    """Detalhe de um livro (404 se não existir)."""
    # TODO(#17)
    raise NotImplementedError
