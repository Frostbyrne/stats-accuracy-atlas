#!/usr/bin/env bash
# Usage: runners/r/run.sh <cases.json|cases.tsv> <out.json>   (needs Rscript on PATH; no build step)
set -euo pipefail
exec Rscript --vanilla "$(dirname "$0")/run.R" "$1" "$2"
