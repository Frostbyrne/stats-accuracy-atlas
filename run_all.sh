#!/usr/bin/env bash
# Run every library runner against cases.json -> results/<lib>.json|tsv
set -u
cd "$(dirname "$0")"
mkdir -p results
PY=${PY:-.venv/bin/python}
JAVA=${JAVA:-java}
$PY to_tsv.py cases.json results/cases.tsv
$PY runners/py/run_scipy.py cases.json results/scipy.json &
for l in jstat stdlib ss; do node runners/js/run.js $l cases.json results/$l.json & done
runners/rust/target/release/runner cases.json results/statrs.json &
runners/go/runner gonum cases.json results/gonum.json &
runners/go/runner gomath cases.json results/gomath.json &
for l in math3 cstat; do $JAVA -cp 'runners/java/lib/*:runners/java' Run $l results/cases.tsv results/$l.tsv & done
runners/cs/out/cs results/cases.tsv results/mathnet.tsv &
wait
$PY versions.py results/versions.json
