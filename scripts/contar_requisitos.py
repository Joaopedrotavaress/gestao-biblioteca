#!/usr/bin/env python3
"""Verifica os requisitos mínimos do trabalho (issue #10).

Requisitos: no mínimo **10 classes/arquivos** e **20 métodos/funções** em ``src/``.

Além do total, conta quantos métodos/funções já estão **implementados**: um stub
do esqueleto (corpo com apenas docstring/comentário e ``raise NotImplementedError``)
não conta como implementado. É esse número que importa na auditoria final.

Uso::

    python scripts/contar_requisitos.py                 # imprime a tabela
    python scripts/contar_requisitos.py --verificar     # exit 1 se abaixo do mínimo
    python scripts/contar_requisitos.py --atualizar-readme
"""

from __future__ import annotations

import argparse
import ast
import sys
from dataclasses import dataclass
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FONTES = RAIZ / "src" / "biblioteca"
README = RAIZ / "README.md"
MARCADOR_INICIO = "<!-- requisitos:inicio -->"
MARCADOR_FIM = "<!-- requisitos:fim -->"

MIN_CLASSES_ARQUIVOS = 10
MIN_METODOS = 20


@dataclass(frozen=True)
class Contagem:
    """Resultado da contagem sobre o código-fonte."""

    arquivos: int
    classes: int
    metodos: int
    metodos_implementados: int

    @property
    def implementados_ok(self) -> bool:
        """Requisitos atendidos considerando apenas código implementado."""
        return (
            max(self.arquivos, self.classes) >= MIN_CLASSES_ARQUIVOS
            and self.metodos_implementados >= MIN_METODOS
        )


def eh_stub(funcao: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    """``True`` se o corpo é só docstring, ``...``/``pass`` e/ou ``raise NotImplementedError``."""
    for no in funcao.body:
        if isinstance(no, ast.Expr) and isinstance(no.value, ast.Constant):
            continue  # docstring ou ``...``
        if isinstance(no, ast.Pass):
            continue
        if isinstance(no, ast.Raise) and no.exc is not None:
            alvo = no.exc.func if isinstance(no.exc, ast.Call) else no.exc
            if isinstance(alvo, ast.Name) and alvo.id == "NotImplementedError":
                continue
        return False
    return True


def contar_codigo(codigo: str) -> tuple[int, int, int]:
    """Retorna ``(classes, metodos, metodos_implementados)`` de um módulo."""
    arvore = ast.parse(codigo)
    classes = metodos = implementados = 0
    protocolos: set[int] = set()
    for no in ast.walk(arvore):
        if isinstance(no, ast.ClassDef):
            classes += 1
            if any(isinstance(b, ast.Name) and b.id == "Protocol" for b in no.bases):
                protocolos.update(id(f) for f in no.body)
        elif isinstance(no, ast.FunctionDef | ast.AsyncFunctionDef):
            metodos += 1
            # Métodos de Protocol são contratos (corpo ``...``), não implementação.
            if id(no) not in protocolos and not eh_stub(no):
                implementados += 1
    return classes, metodos, implementados


def contar(fontes: Path = FONTES) -> Contagem:
    """Conta arquivos, classes e métodos em todos os ``.py`` de ``fontes``."""
    arquivos = classes = metodos = implementados = 0
    for caminho in sorted(fontes.rglob("*.py")):
        arquivos += 1
        c, m, i = contar_codigo(caminho.read_text(encoding="utf-8"))
        classes, metodos, implementados = classes + c, metodos + m, implementados + i
    return Contagem(arquivos, classes, metodos, implementados)


def tabela(contagem: Contagem) -> str:
    """Tabela Markdown para o README."""

    def status(valor: int, minimo: int) -> str:
        return "✔" if valor >= minimo else "✘"

    maior = max(contagem.arquivos, contagem.classes)
    return "\n".join(
        [
            "| Requisito | Exigido | Atual | Situação |",
            "|---|---|---|---|",
            f"| Arquivos `.py` em `src/` | ≥ {MIN_CLASSES_ARQUIVOS} (classes **ou** arquivos) "
            f"| {contagem.arquivos} | {status(maior, MIN_CLASSES_ARQUIVOS)} |",
            f"| Classes | ≥ {MIN_CLASSES_ARQUIVOS} (classes **ou** arquivos) "
            f"| {contagem.classes} | {status(maior, MIN_CLASSES_ARQUIVOS)} |",
            f"| Métodos/funções (total) | ≥ {MIN_METODOS} | {contagem.metodos} "
            f"| {status(contagem.metodos, MIN_METODOS)} |",
            f"| Métodos/funções **implementados** | ≥ {MIN_METODOS} "
            f"| {contagem.metodos_implementados} "
            f"| {status(contagem.metodos_implementados, MIN_METODOS)} |",
            "| Testes automatizados | sim "
            "| unidade · integração · aceitação (BDD + desempenho) | ✔ |",
            "",
            "_Gerado por `python scripts/contar_requisitos.py --atualizar-readme`. "
            "Stubs (`raise NotImplementedError`) e contratos de `Protocol` não contam como "
            "implementados._",
        ]
    )


def atualizar_readme(texto: str, nova_tabela: str) -> str:
    """Substitui o conteúdo entre os marcadores do README."""
    if MARCADOR_INICIO not in texto or MARCADOR_FIM not in texto:
        raise ValueError("marcadores de requisitos não encontrados no README")
    antes, resto = texto.split(MARCADOR_INICIO, 1)
    _, depois = resto.split(MARCADOR_FIM, 1)
    return f"{antes}{MARCADOR_INICIO}\n{nova_tabela}\n{MARCADOR_FIM}{depois}"


def main(argv: list[str] | None = None) -> int:
    """Ponto de entrada da linha de comando."""
    parser = argparse.ArgumentParser(description="Verifica os requisitos mínimos do trabalho.")
    parser.add_argument("--verificar", action="store_true", help="exit 1 se abaixo do mínimo")
    parser.add_argument("--atualizar-readme", action="store_true", help="reescreve a tabela")
    args = parser.parse_args(argv)

    contagem = contar()
    resultado = tabela(contagem)
    print(resultado)

    if args.atualizar_readme:
        texto = README.read_text(encoding="utf-8")
        README.write_text(atualizar_readme(texto, resultado), encoding="utf-8", newline="\n")
        print("\nREADME.md atualizado.")

    if args.verificar and not contagem.implementados_ok:
        print("\nERRO: requisitos mínimos ainda não atendidos com código implementado.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
