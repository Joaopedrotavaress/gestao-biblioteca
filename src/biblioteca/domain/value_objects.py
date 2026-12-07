"""Value objects imutáveis com validação no construtor."""

import re
from dataclasses import dataclass

from biblioteca.domain.exceptions import EmailInvalidoError, ISBNInvalidoError

_EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+$")


@dataclass(frozen=True, slots=True)
class ISBN:
    """ISBN-13 normalizado (apenas dígitos).

    Aceita entrada com hífens/espaços, ex.: ``978-85-7522-403-8``.
    Levanta :class:`~biblioteca.domain.exceptions.ISBNInvalidoError`
    se não tiver 13 dígitos ou se o dígito verificador estiver errado.
    """

    valor: str

    def __post_init__(self) -> None:
        """Normaliza e valida o ISBN."""
        normalizado = self.valor.replace("-", "").replace(" ", "")
        if len(normalizado) != 13 or not normalizado.isdigit():
            raise ISBNInvalidoError(f"ISBN deve ter 13 dígitos: {self.valor!r}")
        if self.calcular_digito_verificador(normalizado[:12]) != int(normalizado[12]):
            raise ISBNInvalidoError(f"Dígito verificador inválido para o ISBN {self.valor!r}")
        object.__setattr__(self, "valor", normalizado)

    @staticmethod
    def calcular_digito_verificador(doze_digitos: str) -> int:
        """Calcula o dígito verificador do ISBN-13 (pesos alternados 1 e 3, módulo 10)."""
        if len(doze_digitos) != 12 or not doze_digitos.isdigit():
            raise ISBNInvalidoError("São necessários exatamente 12 dígitos para o cálculo")
        soma = sum(int(d) * (1 if i % 2 == 0 else 3) for i, d in enumerate(doze_digitos))
        return (10 - soma % 10) % 10

    def __str__(self) -> str:
        """Representação textual (somente dígitos)."""
        return self.valor


@dataclass(frozen=True, slots=True)
class Email:
    """Endereço de e-mail normalizado em minúsculas."""

    valor: str

    def __post_init__(self) -> None:
        """Valida o formato e normaliza para minúsculas.

        Levanta :class:`~biblioteca.domain.exceptions.EmailInvalidoError`.
        """
        normalizado = self.valor.strip().lower()
        if len(normalizado) > 254 or not _EMAIL_RE.fullmatch(normalizado):
            raise EmailInvalidoError(f"E-mail inválido: {self.valor!r}")
        object.__setattr__(self, "valor", normalizado)

    @property
    def dominio(self) -> str:
        """Parte após o ``@``."""
        return self.valor.rsplit("@", 1)[1]

    def __str__(self) -> str:
        """Representação textual."""
        return self.valor
