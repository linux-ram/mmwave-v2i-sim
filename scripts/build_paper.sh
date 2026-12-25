#!/usr/bin/env bash
# Build paper/main.pdf from paper/main.tex.
#
# paper/IEEEtran.cls and paper/cite.sty are vendored (LPPL 1.3 and the cite.sty
# notice), so the build works with a small TeX install such as TinyTeX as well
# as with a full TeX Live.
set -euo pipefail
cd "$(dirname "$0")/.."
source .venv/bin/activate 2>/dev/null || true
export MPLCONFIGDIR="${MPLCONFIGDIR:-$(pwd)/.matplotlib_cache}"
mkdir -p "$MPLCONFIGDIR"
python scripts/generate_validation_report.py
python scripts/generate_readme_assets.py
python scripts/generate_paper_figures.py
cd paper
if command -v tectonic >/dev/null 2>&1; then
  tectonic -X compile main.tex
  echo "Built paper/main.pdf (tectonic)"
elif command -v pdflatex >/dev/null 2>&1; then
  status=0
  pdflatex -interaction=nonstopmode -halt-on-error main.tex >main.build.log 2>&1 || status=$?
  if [ "$status" -eq 0 ]; then
    pdflatex -interaction=nonstopmode -halt-on-error main.tex >main.build.log 2>&1 || status=$?
  fi
  if [ "$status" -ne 0 ]; then
    echo "pdflatex failed (exit $status). Errors from paper/main.build.log:" >&2
    grep -n -A3 '^!' main.build.log >&2 || tail -n 30 main.build.log >&2
    if grep -q "File \`IEEEtran.cls' not found" main.build.log; then
      echo "IEEEtran.cls is missing. It should be in paper/. On Debian/Ubuntu: sudo apt-get install texlive-publishers" >&2
    fi
    exit "$status"
  fi
  rm -f main.build.log
  echo "Built paper/main.pdf (pdflatex)"
else
  echo "Neither tectonic nor pdflatex found; figures and main.tex are ready."
  echo "Install TeX Live (Debian/Ubuntu: texlive-latex-base texlive-latex-recommended texlive-fonts-recommended)"
  echo "or Tectonic (macOS: brew install tectonic)."
  exit 1
fi
test -s main.pdf
