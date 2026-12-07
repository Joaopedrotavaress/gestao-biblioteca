#!/usr/bin/env python3
"""Automatiza o processo de release (Plano de GC, seção 8).

Uso::

    python scripts/release.py status             # versão atual, última tag e itens em [Unreleased]
    python scripts/release.py preparar 0.2.0     # atualiza __version__ e o CHANGELOG
    python scripts/release.py tag 0.2.0          # cria a tag anotada v0.2.0 na main e envia

Fluxo completo:

1. ``git switch -c chore/release-v0.2.0``
2. ``python scripts/release.py preparar 0.2.0``
3. commit ``chore(release): v0.2.0`` + PR + revisão + squash merge
4. ``git switch main && git pull``
5. ``python scripts/release.py tag 0.2.0`` → o pipeline publica a imagem, implanta e cria a Release
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ARQUIVO_VERSAO = RAIZ / "src" / "biblioteca" / "__init__.py"
CHANGELOG = RAIZ / "CHANGELOG.md"
URL_REPO = "https://github.com/gustavoprehl/gestao-biblioteca"

SEMVER = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")
PADRAO_VERSAO = re.compile(r'^__version__ = "([^"]+)"$', re.MULTILINE)
CABECALHO_UNRELEASED = "## [Unreleased]"


class ReleaseError(Exception):
    """Pré-condição do processo de release não atendida."""


def versao_para_tupla(versao: str) -> tuple[int, int, int]:
    """Converte ``"1.2.3"`` em ``(1, 2, 3)``; valida o formato SemVer."""
    m = SEMVER.match(versao)
    if not m:
        raise ReleaseError(f"versão inválida (esperado MAJOR.MINOR.PATCH): {versao!r}")
    return int(m[1]), int(m[2]), int(m[3])


def ler_versao_atual(conteudo: str) -> str:
    """Extrai ``__version__`` do conteúdo de ``__init__.py``."""
    m = PADRAO_VERSAO.search(conteudo)
    if not m:
        raise ReleaseError("__version__ não encontrado em src/biblioteca/__init__.py")
    return m[1]


def atualizar_versao(conteudo: str, nova: str) -> str:
    """Substitui o valor de ``__version__``."""
    return PADRAO_VERSAO.sub(f'__version__ = "{nova}"', conteudo, count=1)


def itens_unreleased(changelog: str) -> str:
    """Texto entre ``## [Unreleased]`` e a próxima seção de versão."""
    if CABECALHO_UNRELEASED not in changelog:
        raise ReleaseError("CHANGELOG.md sem a seção ## [Unreleased]")
    depois = changelog.split(CABECALHO_UNRELEASED, 1)[1]
    proxima = re.search(r"^## \[", depois, re.MULTILINE)
    return (depois[: proxima.start()] if proxima else depois).strip()


def atualizar_changelog(changelog: str, anterior: str, nova: str, data: str) -> str:
    """Move ``[Unreleased]`` para ``[nova] - data`` e atualiza os links de comparação."""
    if not itens_unreleased(changelog):
        raise ReleaseError("[Unreleased] está vazio: nada a lançar")
    if f"## [{nova}]" in changelog:
        raise ReleaseError(f"a versão {nova} já existe no CHANGELOG")

    changelog = changelog.replace(
        CABECALHO_UNRELEASED, f"{CABECALHO_UNRELEASED}\n\n## [{nova}] - {data}", 1
    )
    link_unreleased = re.compile(r"^\[Unreleased\]: .*$", re.MULTILINE)
    novos_links = (
        f"[Unreleased]: {URL_REPO}/compare/v{nova}...HEAD\n"
        f"[{nova}]: {URL_REPO}/compare/v{anterior}...v{nova}"
    )
    if link_unreleased.search(changelog):
        return link_unreleased.sub(novos_links, changelog, count=1)
    return changelog.rstrip("\n") + "\n\n" + novos_links + "\n"


def _git(*args: str) -> str:
    resultado = subprocess.run(
        ["git", *args], cwd=RAIZ, capture_output=True, text=True, check=False
    )
    if resultado.returncode != 0:
        raise ReleaseError(f"git {' '.join(args)} falhou: {resultado.stderr.strip()}")
    return resultado.stdout.strip()


def cmd_status(_: argparse.Namespace) -> None:
    """Mostra a versão atual, a última tag e o que entraria na próxima release."""
    versao = ler_versao_atual(ARQUIVO_VERSAO.read_text(encoding="utf-8"))
    tags = _git("tag", "--list", "v*", "--sort=-v:refname").splitlines()
    print(f"versão no código : {versao}")
    print(f"última tag       : {tags[0] if tags else '(nenhuma)'}")
    itens = itens_unreleased(CHANGELOG.read_text(encoding="utf-8"))
    print("[Unreleased]     :", "\n" + itens if itens else "(vazio)")


def cmd_preparar(args: argparse.Namespace) -> None:
    """Atualiza ``__version__`` e o CHANGELOG para a nova versão."""
    nova: str = args.versao
    conteudo_versao = ARQUIVO_VERSAO.read_text(encoding="utf-8")
    anterior = ler_versao_atual(conteudo_versao)
    if versao_para_tupla(nova) <= versao_para_tupla(anterior):
        raise ReleaseError(f"a nova versão ({nova}) deve ser maior que a atual ({anterior})")

    changelog = atualizar_changelog(
        CHANGELOG.read_text(encoding="utf-8"), anterior, nova, args.data
    )
    ARQUIVO_VERSAO.write_text(
        atualizar_versao(conteudo_versao, nova), encoding="utf-8", newline="\n"
    )
    CHANGELOG.write_text(changelog, encoding="utf-8", newline="\n")
    print(f"versão {anterior} -> {nova}; CHANGELOG atualizado ({args.data}).")
    print(f"Próximo passo: git commit -am 'chore(release): v{nova}' e abrir o PR.")


def cmd_tag(args: argparse.Namespace) -> None:
    """Cria e envia a tag anotada ``vX.Y.Z`` a partir da ``main`` atualizada."""
    nova: str = args.versao
    versao_para_tupla(nova)
    tag = f"v{nova}"
    if _git("branch", "--show-current") != "main":
        raise ReleaseError("a tag deve ser criada a partir da branch main")
    if _git("status", "--porcelain"):
        raise ReleaseError("há alterações não commitadas")
    _git("fetch", "--quiet", "origin", "main", "--tags")
    if _git("rev-parse", "HEAD") != _git("rev-parse", "origin/main"):
        raise ReleaseError("a main local não está igual à origin/main (rode git pull)")
    atual = ler_versao_atual(ARQUIVO_VERSAO.read_text(encoding="utf-8"))
    if atual != nova:
        raise ReleaseError(f"__version__ é {atual}; faça o merge do PR chore(release): {tag} antes")
    if tag in _git("tag", "--list", tag).splitlines():
        raise ReleaseError(f"a tag {tag} já existe (baselines nunca são movidas)")

    _git("tag", "-a", tag, "-m", f"Release {tag}")
    if args.sem_push:
        print(f"tag {tag} criada localmente (não enviada).")
        return
    _git("push", "origin", tag)
    print(
        f"tag {tag} enviada: acompanhe o pipeline em https://app.circleci.com/pipelines/github/gustavoprehl/gestao-biblioteca"
    )


def main(argv: list[str] | None = None) -> int:
    """Ponto de entrada da linha de comando."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="comando", required=True)

    sub.add_parser("status", help="mostra a situação atual").set_defaults(func=cmd_status)

    p_prep = sub.add_parser("preparar", help="atualiza versão e CHANGELOG")
    p_prep.add_argument("versao")
    p_prep.add_argument("--data", default=date.today().isoformat(), help="AAAA-MM-DD")
    p_prep.set_defaults(func=cmd_preparar)

    p_tag = sub.add_parser("tag", help="cria e envia a tag vX.Y.Z")
    p_tag.add_argument("versao")
    p_tag.add_argument("--sem-push", action="store_true", help="não envia a tag ao GitHub")
    p_tag.set_defaults(func=cmd_tag)

    args = parser.parse_args(argv)
    try:
        args.func(args)
    except ReleaseError as erro:
        print(f"ERRO: {erro}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
