#!/usr/bin/env bash
# Usage: runners/boost/run.sh <cases.json|cases.tsv> <out.json>
# A .json input is converted to TSV with to_tsv.py from the repo root first.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
root="$(cd "$here/../.." && pwd)"
in="$1"; out="$2"
case "$in" in
  *.json)
    py="${PY:-$root/.venv/bin/python}"; [ -x "$py" ] || py=python3
    tmp="$(mktemp --suffix=.tsv)"; trap 'rm -f "$tmp"' EXIT
    "$py" "$root/to_tsv.py" "$in" "$tmp"
    in="$tmp" ;;
esac
"$here/boost_runner" "$in" "$out"
