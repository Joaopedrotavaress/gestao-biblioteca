"""Configuração da aplicação via variáveis de ambiente (pydantic-settings).

Os valores podem vir do ambiente ou de um arquivo ``.env`` na raiz do projeto
(veja ``.env.example``). Nenhum segredo deve ter valor padrão no código.
"""

from decimal import Decimal
from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configurações tipadas da aplicação."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Gestão de Biblioteca"
    app_env: Literal["development", "test", "production"] = "development"
    log_level: str = "INFO"

    # SQLite por padrão; Postgres opcional: postgresql+psycopg://user:pass@host:5432/db
    database_url: str = "sqlite:///./biblioteca.db"

    # Commit implantado (injetado no build da imagem). Usado pelo smoke test.
    git_sha: str = "dev"

    # Regras de negócio parametrizáveis (consumidas pela PoliticaBiblioteca, issue #11)
    prazo_emprestimo_dias: int = Field(default=14, ge=1)
    limite_emprestimos_por_usuario: int = Field(default=3, ge=1)
    multa_diaria: Decimal = Field(default=Decimal("1.00"), ge=0)
    multa_maxima: Decimal = Field(default=Decimal("50.00"), ge=0)


@lru_cache
def get_settings() -> Settings:
    """Retorna as configurações carregadas uma única vez (cache)."""
    return Settings()
