"""Formato padrão de erro da API."""

from pydantic import BaseModel, ConfigDict


class ErroResponse(BaseModel):
    """Corpo das respostas de erro de negócio (404, 409 e 422 de domínio)."""

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "codigo": "livro_indisponivel",
                    "mensagem": "Não há exemplares disponíveis de 'Dom Casmurro'",
                }
            ]
        }
    )

    codigo: str
    mensagem: str
