// jStat: the median of the symmetric Beta(0.01, 0.01) is exactly 0.5; jStat.beta.inv returns 0.49999993.
// Run: (cd repros/jstat && npm ci && node beta-inv-median.js)
'use strict';
const lib = require('jstat');
const VERSION = require('jstat/package.json').version;

const CALL = 'jStat.beta.inv(0.5, 0.01, 0.01)';
const TRUE_VALUE = 5.0e-1; // mpmath, 60 digits, rounded to 17 significant digits (see ../truth.py)
const THRESHOLD = 1e-8;   // relative error above which the result counts as wrong

const got = lib.beta.inv(0.5, 0.01, 0.01);
const rel = Math.abs(got - TRUE_VALUE) / Math.abs(TRUE_VALUE);
const bug = !Number.isFinite(got) || !(rel <= THRESHOLD);
console.log([`jStat ${VERSION}`, CALL, `returned: ${got.toPrecision(17)}`,
  `true: ${TRUE_VALUE.toExponential(16)}`, `rel.err: ${rel.toExponential(3)}`,
  bug ? 'PASS-BUG-PRESENT' : 'FAIL-NOT-REPRODUCED'].join(' | '));
