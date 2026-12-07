// stdlib-js: Gamma(shape=1000, rate=1) CDF at its 70th percentile returns 0.69395 (upstream issue #16533, incomplete gamma for large shapes).
// Run: (cd repros/stdlib-js && npm ci && node gamma-cdf-large-shape.js)
'use strict';
const lib = require('@stdlib/stats-base-dists');
const VERSION = require('@stdlib/stats-base-dists/package.json').version;

const CALL = 'gamma.cdf(1016.3382513786677, 1000, 1)';
const TRUE_VALUE = 7.0000000000000038e-1; // mpmath, 60 digits, rounded to 17 significant digits (see ../truth.py)
const THRESHOLD = 1e-8;   // relative error above which the result counts as wrong

const got = lib.gamma.cdf(1016.3382513786677, 1000, 1);
const rel = Math.abs(got - TRUE_VALUE) / Math.abs(TRUE_VALUE);
const bug = !Number.isFinite(got) || !(rel <= THRESHOLD);
console.log([`stdlib-js@stats-base-dists ${VERSION}`, CALL, `returned: ${got.toPrecision(17)}`,
  `true: ${TRUE_VALUE.toExponential(16)}`, `rel.err: ${rel.toExponential(3)}`,
  bug ? 'PASS-BUG-PRESENT' : 'FAIL-NOT-REPRODUCED'].join(' | '));
