"""Logging estruturado: uma linha JSON por evento, na saída padrão."""

import json
import logging
import sys
from datetime import UTC, datetime

_CAMPOS_PADRAO = frozenset(logging.LogRecord("", 0, "", 0, "", (), None).__dict__) | {
    "message",
    "asctime",
    "taskName",
}


class JsonFormatter(logging.Formatter):
    """Formata o registro como JSON, incluindo os campos passados em ``extra=``."""

    def format(self, record: logging.LogRecord) -> str:
        """Serializa o registro."""
        dados: dict[str, object] = {
            "timestamp": datetime.fromtimestamp(record.created, UTC).isoformat(timespec="seconds"),
            "nivel": record.levelname,
            "logger": record.name,
            "mensagem": record.getMessage(),
        }
        dados.update({k: v for k, v in record.__dict__.items() if k not in _CAMPOS_PADRAO})
        if record.exc_info:
            dados["excecao"] = self.formatException(record.exc_info)
        return json.dumps(dados, ensure_ascii=False, default=str)


def configurar_logging(nivel: str = "INFO") -> None:
    """Configura o logger ``biblioteca`` (idempotente)."""
    logger = logging.getLogger("biblioteca")
    logger.setLevel(nivel.upper())
    if not any(isinstance(h.formatter, JsonFormatter) for h in logger.handlers):
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(JsonFormatter())
        logger.addHandler(handler)
    logger.propagate = False
