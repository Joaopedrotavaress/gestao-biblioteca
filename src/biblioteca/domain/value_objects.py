"""Value objects imutáveis com validação no construtor."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ISBN:
    """ISBN-13 normalizado (apenas dígitos).

    Aceita entrada com hífens/espaços, ex.: ``978-85-7522-403-8``.
    Deve levantar :class:`~biblioteca.domain.exceptions.ISBNInvalidoError`
    se não tiver 13 dígitos ou se o dígito verificador estiver errado.
    """

    valor: str

    def __post_init__(self) -> None:
        """Normaliza e valida o ISBN."""
        # TODO(#11): normalizar (remover hífens/espaços) com object.__setattr__ e validar.
        raise NotImplementedError

    @staticmethod
    def calcular_digito_verificador(doze_digitos: str) -> int:
        """Calcula o dígito verificador do ISBN-13 (pesos alternados 1 e 3, módulo 10)."""
        # TODO(#11)
        raise NotImplementedError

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
        # TODO(#11)
        raise NotImplementedError

    @property
    def dominio(self) -> str:
        """Parte após o ``@``."""
        # TODO(#11)
        raise NotImplementedError

    def __str__(self) -> str:
        """Representação textual."""
        return self.valor
