"""Ponto de entrada da aplicação: *app factory* ``create_app``.

Executar localmente::

    uvicorn biblioteca.main:create_app --factory --reload
"""

import logging
import os
import time
from collections.abc import Awaitable, Callable

from fastapi import FastAPI, Request, Response
from sqlalchemy.exc import SQLAlchemyError

from biblioteca import __version__
from biblioteca.api.errors import registrar_handlers
from biblioteca.api.routes import emprestimos, health, livros, multas, reservas, usuarios
from biblioteca.config import Settings, get_settings
from biblioteca.infra.database import build_engine, build_session_factory, init_db
from biblioteca.infra.logging import configurar_logging
from biblioteca.infra.seed import popular_dados_demo

logger = logging.getLogger("biblioteca.api")


async def _registrar_requisicao(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    """Middleware: registra método, caminho, status e duração de cada requisição."""
    inicio = time.perf_counter()
    response = await call_next(request)
    logger.info(
        "requisição atendida",
        extra={
            "metodo": request.method,
            "path": request.url.path,
            "status": response.status_code,
            "duracao_ms": round((time.perf_counter() - inicio) * 1000, 1),
        },
    )
    return response


def create_app(settings: Settings | None = None) -> FastAPI:
    """Cria e configura a aplicação FastAPI.

    Recebe ``settings`` opcionalmente para permitir que os testes injetem
    configurações próprias (ex.: banco SQLite em memória).
    """
    settings = settings or get_settings()
    configurar_logging(settings.log_level)

    app = FastAPI(
        title=settings.app_name,
        version=__version__,
        description="API REST para gestão de livros, usuários, empréstimos, reservas e multas.",
    )

    engine = build_engine(settings.database_url)
    app.state.settings = settings
    app.state.engine = engine
    app.state.session_factory = build_session_factory(engine)

    try:
        init_db(engine)
        if settings.seed_demo and popular_dados_demo(app.state.session_factory):
            logger.info("dados de demonstração inseridos")
    except SQLAlchemyError:
        # O serviço sobe mesmo assim: /health responde 503 e expõe o problema.
        logger.exception("não foi possível inicializar o banco de dados")

    registrar_handlers(app)
    app.middleware("http")(_registrar_requisicao)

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
