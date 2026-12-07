# syntax=docker/dockerfile:1

# ---------- Estágio 1: build do wheel ----------
FROM python:3.15-slim AS builder

WORKDIR /build
RUN pip install --no-cache-dir build
COPY pyproject.toml README.md LICENSE CHANGELOG.md ./
COPY src ./src
RUN python -m build --wheel --outdir /dist

# ---------- Estágio 2: imagem de execução ----------
FROM python:3.15-slim AS runtime

ARG GIT_SHA=dev
LABEL org.opencontainers.image.title="gestao-biblioteca" \
      org.opencontainers.image.description="API de Gestão de Biblioteca" \
      org.opencontainers.image.source="https://github.com/gustavoprehl/gestao-biblioteca" \
      org.opencontainers.image.revision="${GIT_SHA}" \
      org.opencontainers.image.licenses="MIT"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    APP_ENV=production \
    DATABASE_URL=sqlite:////app/data/biblioteca.db \
    GIT_SHA=${GIT_SHA} \
    PORT=8000

RUN groupadd --system app && useradd --system --gid app --home-dir /app app \
    && mkdir -p /app/data && chown -R app:app /app

WORKDIR /app
COPY --from=builder /dist/*.whl /tmp/
RUN pip install /tmp/*.whl && rm -f /tmp/*.whl

USER app
EXPOSE 8000

HEALTHCHECK --interval=10s --timeout=3s --start-period=10s --retries=3 \
    CMD python -c "import os,urllib.request; urllib.request.urlopen(f'http://127.0.0.1:{os.environ[\"PORT\"]}/health', timeout=2)" || exit 1

# PORT é definido pelo Render; localmente usa 8000.
CMD ["sh", "-c", "exec uvicorn biblioteca.main:create_app --factory --host 0.0.0.0 --port ${PORT}"]
