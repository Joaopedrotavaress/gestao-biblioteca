#!/usr/bin/env bash
# =============================================================================
# Script de implantação do pipeline (entregável do trabalho).
#
# Dispara o deploy no Render usando o Deploy Hook do serviço, apontando para a
# imagem exata que passou pelas etapas de commit e aceitação (publicada no GHCR).
#
# Uso:
#   RENDER_DEPLOY_HOOK_URL=https://api.render.com/deploy/srv-xxx?key=yyy \
#   ./scripts/deploy.sh ghcr.io/<dono>/gestao-biblioteca:<sha>
#
# Sem argumento, o Render reimplanta a tag configurada no serviço (latest).
# Alternativa local (sem Render): docker compose up -d --build
# =============================================================================
set -euo pipefail

IMAGE="${1:-}"

if [[ -z "${RENDER_DEPLOY_HOOK_URL:-}" ]]; then
  echo "ERRO: variável RENDER_DEPLOY_HOOK_URL não definida (configure a variável de ambiente no CircleCI)." >&2
  exit 1
fi

url="${RENDER_DEPLOY_HOOK_URL}"
if [[ -n "${IMAGE}" ]]; then
  encoded_image="$(python3 -c 'import sys, urllib.parse; print(urllib.parse.quote(sys.argv[1], safe=""))' "${IMAGE}")"
  url="${url}&imgURL=${encoded_image}"
  echo "==> Implantando imagem: ${IMAGE}"
else
  echo "==> Implantando a imagem configurada no serviço do Render"
fi

# Nunca imprime a URL do hook (contém a chave secreta).
http_code="$(curl --silent --show-error --output /tmp/render_deploy.json \
  --write-out '%{http_code}' --request POST --retry 3 --retry-delay 5 "${url}")"

if [[ "${http_code}" -lt 200 || "${http_code}" -ge 300 ]]; then
  echo "ERRO: Render respondeu HTTP ${http_code}" >&2
  cat /tmp/render_deploy.json >&2 || true
  exit 1
fi

echo "==> Deploy disparado com sucesso (HTTP ${http_code}):"
cat /tmp/render_deploy.json
echo
