#!/usr/bin/env bash
set -eu
export SOURCE_DATE_EPOCH=1798243200 FORCE_SOURCE_DATE=1
cd "$(dirname "$0")"
src="$PWD/src"
python -B src/merge.py "$1"
cd "$1"
for name in workflow ranking forest yield paired_headroom_figure; do
  (cd figures && pdflatex -interaction=batchmode -halt-on-error "$name.tex")
done
latexmk -pdf -interaction=nonstopmode -halt-on-error Ekyc.tex
python -B "$src/append.py" "$PWD"
(cd supplementary && latexmk -pdf -interaction=nonstopmode -halt-on-error supplementary_results_ekyc.tex)
