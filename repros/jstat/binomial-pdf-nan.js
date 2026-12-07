// jStat: binomial PMF at k=17660, n=20000, p=0.9 returns NaN.
// Run: (cd repros/jstat && npm ci && node binomial-pdf-nan.js)
'use strict';
const lib = require('jstat');
const VERSION = require('jstat/package.json').version;

const CALL = 'jStat.binomial.pdf(17660, 20000, 0.9)';
const TRUE_VALUE = 4.4165292578994875e-16; // mpmath, 60 digits, rounded to 17 significant digits (see ../truth.py)
const THRESHOLD = 1e-8;   // relative error above which the result counts as wrong

const got = lib.binomial.pdf(17660, 20000, 0.9);
const rel = Math.abs(got - TRUE_VALUE) / Math.abs(TRUE_VALUE);
const bug = !Number.isFinite(got) || !(rel <= THRESHOLD);
console.log([`jStat ${VERSION}`, CALL, `returned: ${got.toPrecision(17)}`,
  `true: ${TRUE_VALUE.toExponential(16)}`, `rel.err: ${rel.toExponential(3)}`,
  bug ? 'PASS-BUG-PRESENT' : 'FAIL-NOT-REPRODUCED'].join(' | '));
