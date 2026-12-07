// jStat: Poisson CDF at k=180, lambda=100 returns NaN (true value 1 - 2.25e-13).
// Run: (cd repros/jstat && npm ci && node poisson-cdf-nan.js)
'use strict';
const lib = require('jstat');
const VERSION = require('jstat/package.json').version;

const CALL = 'jStat.poisson.cdf(180, 100)';
const TRUE_VALUE = 9.9999999999977469e-1; // mpmath, 60 digits, rounded to 17 significant digits (see ../truth.py)
const THRESHOLD = 1e-8;   // relative error above which the result counts as wrong

const got = lib.poisson.cdf(180, 100);
const rel = Math.abs(got - TRUE_VALUE) / Math.abs(TRUE_VALUE);
const bug = !Number.isFinite(got) || !(rel <= THRESHOLD);
console.log([`jStat ${VERSION}`, CALL, `returned: ${got.toPrecision(17)}`,
  `true: ${TRUE_VALUE.toExponential(16)}`, `rel.err: ${rel.toExponential(3)}`,
  bug ? 'PASS-BUG-PRESENT' : 'FAIL-NOT-REPRODUCED'].join(' | '));
