#!/usr/bin/env bash
# Compile an IEEEtran paper: pdflatex -> bibtex -> pdflatex x2.
# Usage: build.sh [paper-dir] [main-name-without-.tex]
set -uo pipefail
dir="${1:-paper}"; main="${2:-main}"
cd "$dir" || { echo "No such folder: $dir" >&2; exit 2; }

if ! kpsewhich IEEEtran.cls >/dev/null 2>&1; then
  echo "IEEEtran.cls not found. Install it, e.g.: apt-get install -y texlive-publishers texlive-latex-extra texlive-fonts-recommended" >&2
  exit 2
fi

run() { pdflatex -interaction=nonstopmode -halt-on-error "$main" >/dev/null 2>&1; }

if ! run; then
  echo "pdflatex failed. First errors:" >&2
  grep -A6 '^!' "$main.log" | head -40 >&2
  exit 1
fi
if grep -q '\\bibdata' "$main.aux" 2>/dev/null; then bibtex "$main" >/dev/null 2>&1 || echo "bibtex reported problems; see $main.blg" >&2; fi
run; run || { grep -A6 '^!' "$main.log" | head -40 >&2; exit 1; }

pages=$(pdfinfo "$main.pdf" 2>/dev/null | awk '/^Pages:/{print $2}')
echo "Built $dir/$main.pdf (${pages:-?} pages)"
grep -c "Overfull" "$main.log" | xargs -I{} echo "Overfull box warnings: {}"
grep -E "undefined" "$main.log" | head -5
