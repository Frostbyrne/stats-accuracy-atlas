#!/usr/bin/env bash
# Build all runners. With --latest, first upgrade every library to its newest release.
set -euo pipefail
cd "$(dirname "$0")"
JAVAC=${JAVAC:-javac}
if [ "${1:-}" = "--latest" ]; then
  (cd runners/js && npm install --no-audit --no-fund jstat@latest simple-statistics@latest @stdlib/stats-base-dists@latest @stdlib/math-base-special@latest)
  (cd runners/rust && cargo update)
  (cd runners/go && go get gonum.org/v1/gonum@latest && go mod tidy)
  ./fetch_jars.sh
  (cd runners/cs && dotnet add package MathNet.Numerics)
else
  (cd runners/js && npm ci --no-audit --no-fund)
  [ -d runners/java/lib ] || ./fetch_jars.sh
fi
(cd runners/rust && cargo build --release -q)
(cd runners/go && go build -o runner .)
$JAVAC -cp 'runners/java/lib/*' -d runners/java runners/java/Run.java
(cd runners/cs && dotnet build -c Release -o out -v q)
runners/boost/build.sh
runners/gsl/build.sh
if command -v julia >/dev/null || [ -n "${JULIA:-}" ]; then JULIA_NUM_THREADS=1 runners/julia/build.sh; fi
