#!/usr/bin/env python3
"""Recompute every hard-coded TRUE_VALUE in the repro files from first principles
with mpmath at 60 significant digits, and assert that each file's literal matches.

Inputs are the exact IEEE-754 doubles the repros pass to the library (mpf(float)),
so the reference is the true answer for exactly that input.

Usage: python repros/truth.py          (exit status 0 = all literals verified)
       python repros/truth.py --print  (also print the 17-significant-digit values)
"""
import os, re, sys
import mpmath as mp
from mpmath import mpf

mp.mp.dps = 60
HERE = os.path.dirname(os.path.abspath(__file__))
D = lambda v: mpf(float(v))  # exact double -> mpf


def solve_log(f, p, lo, hi):
    """Find x in [lo, hi] (both > 0) with f(x) == p, f monotone, by bisection on log x."""
    lp = mp.log(p)
    a, b = mp.log(lo), mp.log(hi)
    fa = mp.log(f(mp.exp(a))) - lp
    for _ in range(400):
        m = (a + b) / 2
        fm = mp.log(f(mp.exp(m))) - lp
        if (fm > 0) == (fa > 0):
            a, fa = m, fm
        else:
            b = m
    return mp.exp((a + b) / 2)


def ncdf(x):  # standard normal CDF
    return mp.erfc(-x / mp.sqrt(2)) / 2


def t_cdf_neg(t, nu):  # Student t CDF for t < 0, via the regularized incomplete beta
    return mp.betainc(nu / 2, mpf(1) / 2, 0, nu / (nu + t * t), regularized=True) / 2


def normal_quantile(p):
    return -solve_log(lambda y: ncdf(-y), D(p), mpf('1e-3'), mpf(100))


def t_quantile(p, nu):
    nu = D(nu)
    return -solve_log(lambda y: t_cdf_neg(-y, nu), D(p), mpf('1e-6'), mpf('1e60'))


def chi2_pdf(x, k):
    x, k = D(x), D(k)
    return mp.exp((k / 2 - 1) * mp.log(x) - x / 2 - (k / 2) * mp.log(2) - mp.loggamma(k / 2))


def f_pdf(x, d1, d2):
    x, d1, d2 = D(x), D(d1), D(d2)
    lg = (d1 / 2) * mp.log(d1) + (d2 / 2) * mp.log(d2) + (d1 / 2 - 1) * mp.log(x) \
        - ((d1 + d2) / 2) * mp.log(d2 + d1 * x) - mp.log(mp.beta(d1 / 2, d2 / 2))
    return mp.exp(lg)


def gamma_pdf(x, k):  # unit scale
    x, k = D(x), D(k)
    return mp.exp((k - 1) * mp.log(x) - x - mp.loggamma(k))


def P(a, x):  # regularized lower incomplete gamma
    return mp.gammainc(D(a), 0, D(x), regularized=True)


def poisson_cdf(k, lam):  # P(X <= k) = Q(k+1, lam)
    return mp.gammainc(mpf(k) + 1, D(lam), mp.inf, regularized=True)


def poisson_sf(k, lam):  # P(X > k), summed directly
    lam = D(lam)
    return mp.nsum(lambda j: mp.exp(-lam) * lam ** j / mp.factorial(j), [k + 1, mp.inf])


def binom_pmf(k, n, p):
    p = D(p)
    return mp.binomial(n, k) * p ** k * (1 - p) ** (n - k)


# slug -> (repro file relative to repros/, mpmath expression)
CASES = {
    # statrs 0.19.1
    'statrs/chi2-pdf-inf': ('statrs/chi2-pdf-inf.rs', lambda: chi2_pdf(144.62102882497086, 300)),
    'statrs/fisher-pdf-nan': ('statrs/fisher-pdf-nan.rs', lambda: f_pdf(2718399561.4276676, 30, 3)),
    'statrs/erf-half': ('statrs/erf-half.rs', lambda: mp.erf(D(0.5))),
    'statrs/studentst-inv-cdf-tail': ('statrs/studentst-inv-cdf-tail.rs', lambda: t_quantile(1e-15, 0.5)),
    'statrs/gamma-inv-cdf-tail': ('statrs/gamma-inv-cdf-tail.rs', lambda: -mp.log1p(-D(1e-30))),
    # jStat 1.9.6
    'jstat/poisson-cdf-nan': ('jstat/poisson-cdf-nan.js', lambda: poisson_cdf(180, 100)),
    'jstat/binomial-pdf-nan': ('jstat/binomial-pdf-nan.js', lambda: binom_pmf(17660, 20000, 0.9)),
    'jstat/beta-inv-median': ('jstat/beta-inv-median.js', lambda: mpf(1) / 2),  # symmetric beta(a, a)
    'jstat/chisquare-inv-tail': ('jstat/chisquare-inv-tail.js',
                                  lambda: 2 * solve_log(lambda y: P(7.5, y), D(1e-15), mpf('1e-6'), mpf(10))),
    'jstat/normal-inv-tail': ('jstat/normal-inv-tail.js', lambda: normal_quantile(1e-30)),
    # stdlib-js @stdlib/stats-base-dists 0.3.1
    'stdlib-js/gamma-cdf-large-shape': ('stdlib-js/gamma-cdf-large-shape.js', lambda: P(1000, 1016.3382513786677)),
    'stdlib-js/normal-quantile-tail': ('stdlib-js/normal-quantile-tail.js', lambda: normal_quantile(1e-30)),
    # simple-statistics 8.0.0
    'simple-statistics/probit-tail': ('simple-statistics/probit-tail.js', lambda: normal_quantile(1e-30)),
    # Math.NET Numerics 5.0.0
    'mathnet/gamma-cdf-zero': ('mathnet/gamma-cdf-zero.cs', lambda: P(0.01, 1.8309524563808333e-16)),
    'mathnet/chisquared-cdf-zero': ('mathnet/chisquared-cdf-zero.cs',
                                    lambda: mp.gammainc(D(0.1) / 2, 0, D(1.1689264114573042e-20) / 2, regularized=True)),
    # Apache Commons Math 3.6.1
    'commons-math3/GammaDensityZero': ('commons-math3/GammaDensityZero.java', lambda: gamma_pdf(1.8309524563808333e-16, 0.01)),
    'commons-math3/TInverseTail': ('commons-math3/TInverseTail.java', lambda: t_quantile(1e-30, 1e5)),
    'commons-math3/ErfcInvInf': ('commons-math3/ErfcInvInf.java',
                                 lambda: solve_log(lambda y: 1 / mp.erfc(y), 1 / D(1e-20), mpf(1), mpf(20))),
    'commons-math3/NormalInverseTail': ('commons-math3/NormalInverseTail.java', lambda: normal_quantile(1e-30)),
    # Gonum 0.17.0
    'gonum/studentst-quantile-tail': ('gonum/studentst-quantile-tail.go', lambda: t_quantile(1e-30, 1e5)),
    'gonum/poisson-survival-zero': ('gonum/poisson-survival-zero.go', lambda: poisson_sf(6, 0.01)),
    # R base stats
    'r/qf-small-p': ('r/qf-small-p.R', lambda: mp.tan(mp.pi * D(1e-10) / 2) ** 2),  # F(1,1) quantile closed form
    # LibreOffice Calc
    'libreoffice-calc/f-inv-small-p': ('libreoffice-calc/f-inv-small-p.py', lambda: mp.tan(mp.pi * D(1e-15) / 2) ** 2),
    'libreoffice-calc/t-inv-large-df-tail': ('libreoffice-calc/t-inv-large-df-tail.py', lambda: t_quantile(1e-30, 1e5)),
    'libreoffice-calc/f-dist-small-x': ('libreoffice-calc/f-dist-small-x.py',
                                         lambda: 2 / mp.pi * mp.atan(mp.sqrt(D(2.46740110027234e-30)))),
    # Go standard library math
    'go-math/erfcinv-inf': ('go-math/erfcinv-inf.go',
                            lambda: solve_log(lambda y: 1 / mp.erfc(y), 1 / D(1e-20), mpf(1), mpf(20))),
}

LIT = re.compile(r'TRUE_VALUE\b[^=\n]*=\s*([-+0-9.eE]+)')


def main():
    show = '--print' in sys.argv
    bad = 0
    for slug, (rel, fn) in CASES.items():
        v = fn()
        s17 = mp.nstr(v, 17, min_fixed=1, max_fixed=0)  # always exponent form
        path = os.path.join(HERE, rel)
        if not os.path.exists(path):
            print(f'MISSING  {slug}: {rel} not found (true = {s17})'); bad += 1; continue
        m = LIT.search(open(path).read())
        if not m:
            print(f'NOLITERAL {slug}: no TRUE_VALUE literal in {rel}'); bad += 1; continue
        lit = mpf(m.group(1))
        rel_err = abs(lit - v) / abs(v)
        ok = rel_err <= mpf('1e-16')  # 17 significant digits
        bad += not ok
        print(f"{'OK      ' if ok else 'MISMATCH'} {slug:40s} file={m.group(1):26s} mpmath={s17}"
              + ('' if ok else f'  rel.diff={mp.nstr(rel_err, 3)}'))
        if show:
            print(f'           {mp.nstr(v, 25)}')
    if bad:
        print(f'\n{bad} problem(s)'); sys.exit(1)
    print(f'\nall {len(CASES)} true values verified with mpmath at {mp.mp.dps} digits')


if __name__ == '__main__':
    main()
