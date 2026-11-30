"""Ponto de entrada da aplicação: *app factory* ``create_app``.

Executar localmente::

    uvicorn biblioteca.main:create_app --factory --reload
"""

import os

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from biblioteca import __version__
from biblioteca.api.routes import emprestimos, health, livros, multas, reservas, usuarios
from biblioteca.config import Settings, get_settings
from biblioteca.infra.database import build_engine, build_session_factory


async def _nao_implementado_handler(request: Request, exc: Exception) -> JSONResponse:
    """Converte ``NotImplementedError`` dos stubs do esqueleto em HTTP 501."""
    return JSONResponse(
        status_code=501,
        content={"detail": "Funcionalidade ainda não implementada", "path": request.url.path},
    )


def create_app(settings: Settings | None = None) -> FastAPI:
    """Cria e configura a aplicação FastAPI.

    Recebe ``settings`` opcionalmente para permitir que os testes injetem
    configurações próprias (ex.: banco SQLite em memória).
    """
    settings = settings or get_settings()

    app = FastAPI(
        title=settings.app_name,
        version=__version__,
        description="API REST para gestão de livros, usuários, empréstimos, reservas e multas.",
    )

    engine = build_engine(settings.database_url)
    app.state.settings = settings
    app.state.engine = engine
    app.state.session_factory = build_session_factory(engine)

    # TODO(#18): registrar handlers de exceções de domínio, logging estruturado e seed.
    app.add_exception_handler(NotImplementedError, _nao_implementado_handler)

    app.include_router(health.router)
    app.include_router(livros.router)
    app.include_router(usuarios.router)
    app.include_router(emprestimos.router)
    app.include_router(reservas.router)
    app.include_router(multas.router)
    return app


def run() -> None:  # pragma: no cover - atalho de linha de comando
    """Sobe o servidor com uvicorn (comando ``biblioteca``)."""
    import uvicorn

    uvicorn.run(
        "biblioteca.main:create_app",
        factory=True,
        host="0.0.0.0",  # necessário dentro do container
        port=int(os.getenv("PORT", "8000")),
    )
