"""Entidade Autor."""

from dataclasses import dataclass


@dataclass(slots=True)
class Autor:
    """Autor de um ou mais livros."""

    nome: str
    nacionalidade: str | None = None
    id: int | None = None

    def nome_citacao(self) -> str:
        """Retorna o nome no formato de citação ABNT: ``SOBRENOME, Prenomes``."""
        partes = self.nome.split()
        if len(partes) <= 1:
            return self.nome.strip().upper()
        return f"{partes[-1].upper()}, {' '.join(partes[:-1])}"
