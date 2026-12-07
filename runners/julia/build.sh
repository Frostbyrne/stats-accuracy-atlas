#!/usr/bin/env bash
# Install/upgrade Distributions.jl, SpecialFunctions.jl, JSON.jl to their latest releases and precompile.
# Usage (from repo root): runners/julia/build.sh   (uses $JULIA or `julia` on PATH)
set -euo pipefail
cd "$(dirname "$0")"
JULIA=${JULIA:-julia}
export JULIA_NUM_THREADS=1
"$JULIA" --project=. -e 'using Pkg; Pkg.update(); Pkg.instantiate(); Pkg.precompile()'
