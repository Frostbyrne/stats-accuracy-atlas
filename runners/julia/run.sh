#!/usr/bin/env bash
# Usage: runners/julia/run.sh <cases.json|cases.tsv> <out.json>
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
JULIA=${JULIA:-julia}
export JULIA_NUM_THREADS=1
exec "$JULIA" --startup-file=no --project="$HERE" "$HERE/run.jl" "$1" "$2"
