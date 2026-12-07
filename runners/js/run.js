// Usage: node run.js <lib: jstat|ss> cases.json out.json
const fs = require('fs');
const lib = process.argv[2];
const cases = JSON.parse(fs.readFileSync(process.argv[3]));

const jStat = require('jstat');
const ss = require('simple-statistics');
const sd = require('@stdlib/stats-base-dists');
const sm = require('@stdlib/math-base-special');

function stdlibEval(c) {
  const p = c.params, x = c.x;
  if (c.dist === 'special') {
    switch (c.fn) {
      case 'lgamma': return sm.gammaln(p[0]);
      case 'gamma': return sm.gamma(p[0]);
      case 'erf': return sm.erf(p[0]);
      case 'erfc': return sm.erfc(p[0]);
      case 'erfinv': return sm.erfinv(p[0]);
      case 'erfcinv': return sm.erfcinv(p[0]);
      case 'gammainc_lower': return sm.gammainc(p[1], p[0], true, false);
      case 'gammainc_upper': return sm.gammainc(p[1], p[0], true, true);
      case 'betainc': return sm.betainc(p[0], p[1], p[2], true, false);
      case 'lbeta': return sm.betaln(p[0], p[1]);
    }
    return undefined;
  }
  const M = {
    normal: [sd.normal, [p[0], p[1]]], t: [sd.t, [p[0]]], chi2: [sd.chisquare, [p[0]]],
    gamma: [sd.gamma, [p[0], 1 / p[1]]], f: [sd.f, [p[0], p[1]]], beta: [sd.beta, [p[0], p[1]]],
    binomial: [sd.binomial, [p[0], p[1]]], poisson: [sd.poisson, [p[0]]],
  }[c.dist];
  if (!M) return undefined;
  const [o, a] = M;
  switch (c.fn) {
    case 'cdf': return o.cdf(x, ...a);
    case 'pdf': return (o.pdf || o.pmf)(x, ...a);
    case 'ppf': return o.quantile ? o.quantile(x, ...a) : undefined;
  }
}

function jstatEval(c) {
  const p = c.params, x = c.x;
  const D = {
    normal: [jStat.normal, (f) => f(x, p[0], p[1]), (f) => f(x, p[0], p[1])],
    t: [jStat.studentt, (f) => f(x, p[0]), (f) => f(x, p[0])],
    chi2: [jStat.chisquare, (f) => f(x, p[0]), (f) => f(x, p[0])],
    gamma: [jStat.gamma, (f) => f(x, p[0], p[1]), (f) => f(x, p[0], p[1])],
    f: [jStat.centralF, (f) => f(x, p[0], p[1]), (f) => f(x, p[0], p[1])],
    beta: [jStat.beta, (f) => f(x, p[0], p[1]), (f) => f(x, p[0], p[1])],
    binomial: [jStat.binomial, (f) => f(x, p[0], p[1])],
    poisson: [jStat.poisson, (f) => f(x, p[0])],
  };
  if (c.dist === 'special') {
    const a = p;
    switch (c.fn) {
      case 'lgamma': return jStat.gammaln(a[0]);
      case 'gamma': return jStat.gammafn(a[0]);
      case 'erf': return jStat.erf(a[0]);
      case 'erfc': return jStat.erfc(a[0]);
      case 'erfcinv': return jStat.erfcinv(a[0]);
      case 'gammainc_lower': return jStat.lowRegGamma(a[0], a[1]);
      case 'betainc': return jStat.ibeta(a[0], a[1], a[2]);
      case 'lbeta': return jStat.betaln(a[0], a[1]);
    }
    return undefined;
  }
  const d = D[c.dist];
  if (!d) return undefined;
  const [obj, call] = d;
  switch (c.fn) {
    case 'cdf': return call(obj.cdf);
    case 'pdf': return call(obj.pdf || obj.pmf);
    case 'ppf': return obj.inv ? call(obj.inv) : undefined;
  }
}

function ssEval(c) {
  const p = c.params, x = c.x;
  if (c.dist === 'special') {
    switch (c.fn) {
      case 'erf': return ss.errorFunction(p[0]);
      case 'erfinv': return ss.inverseErrorFunction(p[0]);
      case 'gamma': return ss.gamma(p[0]);
      case 'lgamma': return ss.gammaln(p[0]);
    }
    return undefined;
  }
  if (c.dist === 'normal' && p[0] === 0 && p[1] === 1) {
    switch (c.fn) {
      case 'cdf': return ss.cumulativeStdNormalProbability(x);
      case 'ppf': return ss.probit(x);
    }
  }
  return undefined;
}

const out = {};
for (const c of cases) {
  let v;
  try {
    v = lib === 'jstat' ? jstatEval(c) : lib === 'stdlib' ? stdlibEval(c) : ssEval(c);
  } catch (e) {
    v = 'ERR:' + e.message;
  }
  if (v === undefined) continue;
  out[c.id] = (typeof v === 'number' && !isFinite(v)) ? String(v) : v;
}
fs.writeFileSync(process.argv[4], JSON.stringify(out));
