#!/usr/bin/env bash
# =============================================================================
# Smoke test pós-implantação: aguarda GET /health responder 200 com status "ok"
# e, se EXPECTED_COMMIT for informado, confirma que a versão nova está no ar.
#
# Uso:
#   ./scripts/smoke_test.sh https://gestao-biblioteca.onrender.com
#   EXPECTED_COMMIT=<sha> TIMEOUT_SECONDS=900 ./scripts/smoke_test.sh <url>
# =============================================================================
set -euo pipefail

BASE_URL="${1:?Uso: smoke_test.sh <base_url>}"
BASE_URL="${BASE_URL%/}"
EXPECTED_COMMIT="${EXPECTED_COMMIT:-}"
TIMEOUT_SECONDS="${TIMEOUT_SECONDS:-600}"
INTERVAL_SECONDS="${INTERVAL_SECONDS:-15}"

echo "==> Smoke test em ${BASE_URL}/health (timeout ${TIMEOUT_SECONDS}s)"
[[ -n "${EXPECTED_COMMIT}" ]] && echo "    aguardando commit ${EXPECTED_COMMIT}"

deadline=$(( $(date +%s) + TIMEOUT_SECONDS ))
while (( $(date +%s) < deadline )); do
  body="$(curl --silent --max-time 30 "${BASE_URL}/health" || true)"
  status="$(python3 -c 'import json,sys; print(json.loads(sys.argv[1]).get("status",""))' "${body}" 2>/dev/null || true)"
  commit="$(python3 -c 'import json,sys; print(json.loads(sys.argv[1]).get("commit",""))' "${body}" 2>/dev/null || true)"

  if [[ "${status}" == "ok" && ( -z "${EXPECTED_COMMIT}" || "${commit}" == "${EXPECTED_COMMIT}" ) ]]; then
    echo "==> OK: ${body}"
    exit 0
  fi
  echo "    ainda não (status='${status:-sem resposta}', commit='${commit}'); nova tentativa em ${INTERVAL_SECONDS}s"
  sleep "${INTERVAL_SECONDS}"
done

echo "ERRO: smoke test falhou após ${TIMEOUT_SECONDS}s" >&2
exit 1
