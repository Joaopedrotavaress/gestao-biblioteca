"""Testes de unidade do walking skeleton (configuração, versão, estrutura)."""

import importlib
import pkgutil
import re
from decimal import Decimal

import pytest

import biblioteca
from biblioteca.config import Settings
from biblioteca.infra.database import build_engine, check_connection


def test_versao_segue_semver() -> None:
    assert re.fullmatch(r"\d+\.\d+\.\d+", biblioteca.__version__)


def test_settings_tem_valores_padrao_das_regras_de_negocio() -> None:
    settings = Settings(_env_file=None)  # type: ignore[call-arg]

    assert settings.prazo_emprestimo_dias == 14
    assert settings.limite_emprestimos_por_usuario == 3
    assert settings.multa_diaria == Decimal("1.00")
    assert settings.database_url.startswith("sqlite")


def test_settings_le_variaveis_de_ambiente(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_SHA", "abc123")
    monkeypatch.setenv("PRAZO_EMPRESTIMO_DIAS", "7")

    settings = Settings(_env_file=None)  # type: ignore[call-arg]

    assert settings.git_sha == "abc123"
    assert settings.prazo_emprestimo_dias == 7


def test_check_connection_com_sqlite_em_memoria() -> None:
    assert check_connection(build_engine("sqlite:///:memory:")) is True


def test_todos_os_modulos_do_pacote_sao_importaveis() -> None:
    """Garante que nenhum módulo tem erro de import (inclusive os stubs)."""
    modulos = [m.name for m in pkgutil.walk_packages(biblioteca.__path__, prefix="biblioteca.")]

    for nome in modulos:
        importlib.import_module(nome)

    assert len(modulos) >= 10
