#!/usr/bin/env bash
# Build the GSL runner. Requires libgsl-dev (headers + libgsl, libgslcblas).
set -euo pipefail
cd "$(dirname "$0")"
CFLAGS="$(pkg-config --cflags gsl 2>/dev/null || true)"
LIBS="$(pkg-config --libs gsl 2>/dev/null || echo -lgsl -lgslcblas -lm)"
${CC:-cc} -O2 -std=c99 -Wall -Wextra $CFLAGS -o gsl_runner main.c $LIBS -lm
