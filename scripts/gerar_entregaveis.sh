#!/usr/bin/env bash
# =============================================================================
# Gera os entregáveis da disciplina a partir de uma versão do repositório:
#   - plano-gc-<versao>.pdf          (Plano de GC, via pandoc + XeLaTeX)
#   - gestao-biblioteca-<versao>.zip (repositório na referência indicada, via git archive)
#   - apresentacao-<versao>.pdf      (se docs/apresentacao/apresentacao.pdf existir)
#   - SHA256SUMS                     (para a auditoria física)
#
# Uso:
#   ./scripts/gerar_entregaveis.sh                 # versão = git describe, ref = HEAD
#   ./scripts/gerar_entregaveis.sh v1.0.0          # ref = a própria tag
#
# Requisitos: git, pandoc e XeLaTeX (no CI: apt-get install pandoc texlive-xetex
# texlive-latex-extra fonts-dejavu). Sem pandoc, só o zip é gerado.
# =============================================================================
set -euo pipefail

cd "$(git rev-parse --show-toplevel)"

VERSAO="${1:-$(git describe --tags --always --dirty)}"
REF="${1:-HEAD}"
SAIDA="${SAIDA:-dist/entregaveis}"

mkdir -p "${SAIDA}"
echo "==> Gerando entregáveis da versão ${VERSAO} (ref ${REF}) em ${SAIDA}/"

# --- 1. Plano de GC em PDF ----------------------------------------------------
if command -v pandoc >/dev/null 2>&1; then
  git show "${REF}:docs/plano-gc/README.md" > "${SAIDA}/.plano.md"
  pandoc "${SAIDA}/.plano.md" \
    --from markdown \
    --pdf-engine=xelatex \
    --toc --toc-depth=2 \
    --include-in-header=docs/plano-gc/pdf-header.tex \
    -V documentclass=article -V fontsize=11pt -V geometry:margin=2.2cm \
    -V mainfont="DejaVu Serif" -V sansfont="DejaVu Sans" -V monofont="DejaVu Sans Mono" \
    -V colorlinks=true -V linkcolor=blue -V urlcolor=blue -V toccolor=black \
    -M date="Versão ${VERSAO} — $(date +%d/%m/%Y)" \
    -o "${SAIDA}/plano-gc-${VERSAO}.pdf"
  rm -f "${SAIDA}/.plano.md"
  echo "    plano-gc-${VERSAO}.pdf"
else
  echo "    AVISO: pandoc não encontrado — PDF do plano não gerado" >&2
fi

# --- 2. Repositório zipado ----------------------------------------------------
git archive --format=zip --prefix="gestao-biblioteca/" \
  -o "${SAIDA}/gestao-biblioteca-${VERSAO}.zip" "${REF}"
echo "    gestao-biblioteca-${VERSAO}.zip"

# --- 3. Slides (se já existirem) ----------------------------------------------
if git cat-file -e "${REF}:docs/apresentacao/apresentacao.pdf" 2>/dev/null; then
  git show "${REF}:docs/apresentacao/apresentacao.pdf" > "${SAIDA}/apresentacao-${VERSAO}.pdf"
  echo "    apresentacao-${VERSAO}.pdf"
fi

# --- 4. Somas de verificação --------------------------------------------------
(cd "${SAIDA}" && sha256sum -- *.pdf *.zip 2>/dev/null > SHA256SUMS || true)
echo "==> Concluído:"
ls -lh "${SAIDA}"
