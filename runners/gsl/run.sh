#!/usr/bin/env bash
# Usage: runners/gsl/run.sh <cases.json|cases.tsv> <out.json>
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
in="$1"; out="$2"
if [[ "$in" == *.json ]]; then
  tmp="$(mktemp --suffix=.tsv)"; trap 'rm -f "$tmp"' EXIT
  "${PYTHON:-python3}" "$HERE/../../to_tsv.py" "$in" "$tmp"
  in="$tmp"
fi
exec "$HERE/gsl_runner" "$in" "$out"
