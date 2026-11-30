"""Engine e sessão do SQLAlchemy.

Suporta SQLite (padrão) e Postgres via ``DATABASE_URL``.
"""

from collections.abc import Iterator

from sqlalchemy import Engine, create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool


def build_engine(database_url: str) -> Engine:
    """Cria o engine adequado ao banco.

    Para SQLite em memória usa ``StaticPool`` para que todas as conexões
    compartilhem o mesmo banco (necessário nos testes de integração).
    """
    if database_url.startswith("sqlite"):
        kwargs: dict[str, object] = {"connect_args": {"check_same_thread": False}}
        if ":memory:" in database_url or database_url in {"sqlite://", "sqlite:///"}:
            kwargs["poolclass"] = StaticPool
        return create_engine(database_url, **kwargs)
    return create_engine(database_url, pool_pre_ping=True)


def build_session_factory(engine: Engine) -> sessionmaker[Session]:
    """Fábrica de sessões vinculada ao engine."""
    return sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def session_scope(factory: sessionmaker[Session]) -> Iterator[Session]:
    """Gera uma sessão com commit ao final e rollback em caso de erro."""
    session = factory()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def check_connection(engine: Engine) -> bool:
    """Executa ``SELECT 1`` para verificar se o banco responde."""
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except SQLAlchemyError:
        return False
    return True


def init_db(engine: Engine) -> None:
    """Cria as tabelas a partir dos modelos ORM."""
    # TODO(#15): Base.metadata.create_all(engine) após definir os modelos;
    # chamar a partir de create_app (ou de um lifespan).
    raise NotImplementedError
