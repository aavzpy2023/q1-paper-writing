#!/usr/bin/env bash
# Builds paper.pdf. Needs the macro files in ../latex, so run the pipeline first.
set -euo pipefail
cd "$(dirname "$0")"
latexmk -pdf -interaction=nonstopmode -halt-on-error paper.tex
