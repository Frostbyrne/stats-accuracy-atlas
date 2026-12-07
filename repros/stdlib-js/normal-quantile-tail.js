// stdlib-js: standard normal quantile at p=1e-30 returns -Infinity (true -11.464).
// Run: (cd repros/stdlib-js && npm ci && node normal-quantile-tail.js)
'use strict';
const lib = require('@stdlib/stats-base-dists');
const VERSION = require('@stdlib/stats-base-dists/package.json').version;

const CALL = 'normal.quantile(1e-30, 0, 1)';
const TRUE_VALUE = -1.1464024688443616e+1; // mpmath, 60 digits, rounded to 17 significant digits (see ../truth.py)
const THRESHOLD = 1e-8;   // relative error above which the result counts as wrong

const got = lib.normal.quantile(1e-30, 0, 1);
const rel = Math.abs(got - TRUE_VALUE) / Math.abs(TRUE_VALUE);
const bug = !Number.isFinite(got) || !(rel <= THRESHOLD);
console.log([`stdlib-js@stats-base-dists ${VERSION}`, CALL, `returned: ${got.toPrecision(17)}`,
  `true: ${TRUE_VALUE.toExponential(16)}`, `rel.err: ${rel.toExponential(3)}`,
  bug ? 'PASS-BUG-PRESENT' : 'FAIL-NOT-REPRODUCED'].join(' | '));
