// jStat: chi-square(15) quantile at p=1e-15 is off by 30% (0.0499 vs 0.0717).
// Run: (cd repros/jstat && npm ci && node chisquare-inv-tail.js)
'use strict';
const lib = require('jstat');
const VERSION = require('jstat/package.json').version;

const CALL = 'jStat.chisquare.inv(1e-15, 15)';
const TRUE_VALUE = 7.1749978547764583e-2; // mpmath, 60 digits, rounded to 17 significant digits (see ../truth.py)
const THRESHOLD = 1e-8;   // relative error above which the result counts as wrong

const got = lib.chisquare.inv(1e-15, 15);
const rel = Math.abs(got - TRUE_VALUE) / Math.abs(TRUE_VALUE);
const bug = !Number.isFinite(got) || !(rel <= THRESHOLD);
console.log([`jStat ${VERSION}`, CALL, `returned: ${got.toPrecision(17)}`,
  `true: ${TRUE_VALUE.toExponential(16)}`, `rel.err: ${rel.toExponential(3)}`,
  bug ? 'PASS-BUG-PRESENT' : 'FAIL-NOT-REPRODUCED'].join(' | '));
