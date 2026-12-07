"""Testes de unidade dos value objects ISBN e Email."""

import pytest

from biblioteca.domain.exceptions import EmailInvalidoError, ISBNInvalidoError
from biblioteca.domain.value_objects import ISBN, Email


class TestISBN:
    def test_normaliza_hifens_e_espacos(self) -> None:
        assert ISBN("978-85-359-1484-9").valor == "9788535914849"
        assert str(ISBN("978 85 359 1484 9")) == "9788535914849"

    @pytest.mark.parametrize(
        ("doze", "digito"),
        [("978853591484", 9), ("978030640615", 7), ("978000000000", 2), ("978316148410", 0)],
    )
    def test_calcula_digito_verificador(self, doze: str, digito: int) -> None:
        assert ISBN.calcular_digito_verificador(doze) == digito

    @pytest.mark.parametrize(
        "invalido",
        [
            "",
            "12345",
            "978853591484",  # 12 dígitos
            "97885359148490",  # 14 dígitos
            "978853591484X",  # caractere não numérico
            "9788535914840",  # dígito verificador errado
            "8535914846",  # ISBN-10 não é aceito
        ],
    )
    def test_rejeita_isbn_invalido(self, invalido: str) -> None:
        with pytest.raises(ISBNInvalidoError):
            ISBN(invalido)

    def test_calculo_exige_doze_digitos(self) -> None:
        with pytest.raises(ISBNInvalidoError):
            ISBN.calcular_digito_verificador("123")

    def test_igualdade_por_valor_e_imutabilidade(self) -> None:
        isbn = ISBN("9788535914849")

        assert isbn == ISBN("978-85-359-1484-9")
        assert hash(isbn) == hash(ISBN("978-85-359-1484-9"))
        with pytest.raises(AttributeError):
            isbn.valor = "outro"  # type: ignore[misc]


class TestEmail:
    def test_normaliza_para_minusculas_e_remove_espacos(self) -> None:
        email = Email("  Ana.Souza@Exemplo.COM ")

        assert email.valor == "ana.souza@exemplo.com"
        assert str(email) == "ana.souza@exemplo.com"
        assert email.dominio == "exemplo.com"

    @pytest.mark.parametrize(
        "invalido",
        ["", "ana", "ana@", "@exemplo.com", "ana@exemplo", "ana souza@exemplo.com", "a@b@c.com"],
    )
    def test_rejeita_email_invalido(self, invalido: str) -> None:
        with pytest.raises(EmailInvalidoError):
            Email(invalido)

    def test_rejeita_email_longo_demais(self) -> None:
        with pytest.raises(EmailInvalidoError):
            Email("a" * 250 + "@exemplo.com")
