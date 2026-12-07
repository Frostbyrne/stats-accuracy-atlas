"""High-precision reference implementations (mpmath, 50 digits).

Canonical parameterizations used by every runner:
  normal(mu, sigma)    t(nu)          chi2(k)          gamma(k, theta)  [shape, SCALE]
  f(d1, d2)            beta(a, b)     binomial(n, p)   poisson(lam)
"""
import mpmath as mp

mp.mp.dps = 50
INF = mp.inf


def _reg_beta(a, b, x):  # I_x(a,b), lower
    return mp.betainc(a, b, 0, x, regularized=True)


def _P(a, x):
    return mp.gammainc(a, 0, x, regularized=True)


def _Q(a, x):
    return mp.gammainc(a, x, INF, regularized=True)


def cdf_sf(dist, params, x):
    """Return (cdf, sf) at x as mpf, each computed without cancellation."""
    x = mp.mpf(x)
    p = [mp.mpf(v) for v in params]
    if dist == "normal":
        mu, s = p
        z = (x - mu) / (s * mp.sqrt(2))
        return mp.erfc(-z) / 2, mp.erfc(z) / 2
    if dist == "t":
        (nu,) = p
        if x == 0:
            return mp.mpf(0.5), mp.mpf(0.5)
        tail = _reg_beta(nu / 2, mp.mpf(0.5), nu / (nu + x * x)) / 2  # P(T < -|x|)
        return (tail, 1 - tail) if x < 0 else (1 - tail, tail)
    if dist == "chi2":
        (k,) = p
        if x <= 0:
            return mp.mpf(0), mp.mpf(1)
        return _P(k / 2, x / 2), _Q(k / 2, x / 2)
    if dist == "gamma":
        k, th = p
        if x <= 0:
            return mp.mpf(0), mp.mpf(1)
        return _P(k, x / th), _Q(k, x / th)
    if dist == "f":
        d1, d2 = p
        if x <= 0:
            return mp.mpf(0), mp.mpf(1)
        den = d1 * x + d2
        return _reg_beta(d1 / 2, d2 / 2, d1 * x / den), _reg_beta(d2 / 2, d1 / 2, d2 / den)
    if dist == "beta":
        a, b = p
        if x <= 0:
            return mp.mpf(0), mp.mpf(1)
        if x >= 1:
            return mp.mpf(1), mp.mpf(0)
        # 1 - x must be exact: raise precision by the exponent of x
        bits = max(mp.mp.prec, int(-mp.log(x, 2)) + 120) if x < 0.5 else mp.mp.prec
        with mp.workprec(bits):
            omx = 1 - x
        return _reg_beta(a, b, x), _reg_beta(b, a, omx)
    if dist == "binomial":
        n, pr = p
        k = mp.floor(x)
        if k < 0:
            return mp.mpf(0), mp.mpf(1)
        if k >= n:
            return mp.mpf(1), mp.mpf(0)
        return _reg_beta(n - k, k + 1, 1 - pr), _reg_beta(k + 1, n - k, pr)
    if dist == "poisson":
        (lam,) = p
        k = mp.floor(x)
        if k < 0:
            return mp.mpf(0), mp.mpf(1)
        return _Q(k + 1, lam), _P(k + 1, lam)
    raise ValueError(dist)


def pdf(dist, params, x):
    x = mp.mpf(x)
    p = [mp.mpf(v) for v in params]
    if dist == "normal":
        mu, s = p
        return mp.npdf(x, mu, s)
    if dist == "t":
        (nu,) = p
        return mp.gamma((nu + 1) / 2) / (mp.sqrt(nu * mp.pi) * mp.gamma(nu / 2)) * (1 + x * x / nu) ** (-(nu + 1) / 2)
    if dist == "chi2":
        (k,) = p
        if x <= 0:
            return mp.mpf(0)
        return mp.exp((k / 2 - 1) * mp.log(x) - x / 2 - (k / 2) * mp.log(2) - mp.loggamma(k / 2))
    if dist == "gamma":
        k, th = p
        if x <= 0:
            return mp.mpf(0)
        return mp.exp((k - 1) * mp.log(x) - x / th - k * mp.log(th) - mp.loggamma(k))
    if dist == "f":
        d1, d2 = p
        if x <= 0:
            return mp.mpf(0)
        return mp.exp((d1 / 2) * mp.log(d1 * x) + (d2 / 2) * mp.log(d2) - ((d1 + d2) / 2) * mp.log(d1 * x + d2)
                      - mp.log(x) - mp.log(mp.beta(d1 / 2, d2 / 2)))
    if dist == "beta":
        a, b = p
        if x <= 0 or x >= 1:
            return mp.mpf(0)
        return mp.exp((a - 1) * mp.log(x) + (b - 1) * mp.log(1 - x) - mp.log(mp.beta(a, b)))
    if dist == "binomial":
        n, pr = p
        k = x
        if k < 0 or k > n or k != mp.floor(k):
            return mp.mpf(0)
        return mp.binomial(n, k) * pr ** k * (1 - pr) ** (n - k)
    if dist == "poisson":
        (lam,) = p
        k = x
        if k < 0 or k != mp.floor(k):
            return mp.mpf(0)
        return mp.exp(k * mp.log(lam) - lam - mp.loggamma(k + 1))
    raise ValueError(dist)


def support(dist, params):
    if dist in ("normal", "t"):
        return -INF, INF
    if dist == "beta":
        return mp.mpf(0), mp.mpf(1)
    return mp.mpf(0), INF


def ppf(dist, params, q):
    """Continuous quantile: x with cdf(x)=q (solved via sf for q>0.5).

    Bisection on the log of the tail probability; for positive supports the
    bisection runs in log(x) so it spans hundreds of decades.
    """
    q = mp.mpf(q)
    if q == 0.5 and dist in ("normal", "t"):  # exact median of symmetric distributions
        return mp.mpf(params[0]) if dist == "normal" else mp.mpf(0)
    lower = q <= 0.5
    lt = mp.log(q if lower else 1 - q)

    def above(x):  # True if x is at/above the quantile
        c, s = cdf_sf(dist, params, x)
        if lower:
            return c > 0 and mp.log(c) >= lt
        return s <= 0 or mp.log(s) <= lt

    lo, hi = support(dist, params)
    if lo == -INF:
        a, b = mp.mpf(-1), mp.mpf(1)
        while not above(b):
            b *= 2
        while above(a):
            a *= 2
        for _ in range(500):
            m = (a + b) / 2
            if above(m):
                b = m
            else:
                a = m
            if abs(b - a) <= mp.mpf(10) ** -42 * max(1, abs(m)):
                break
        r = (a + b) / 2
        return mp.mpf(0) if abs(r) < mp.mpf(10) ** -35 else r
    # positive support: bisect in u = log(x)
    if hi == 1:
        ub = mp.mpf(0)
    else:
        ub = mp.mpf(1)
        while not above(mp.exp(ub)):
            ub *= 2
    ua = mp.mpf(-1)
    while above(mp.exp(ua)):
        ua *= 2
        if ua < -3000:
            return mp.mpf(0)
    for _ in range(600):
        m = (ua + ub) / 2
        if above(mp.exp(m)):
            ub = m
        else:
            ua = m
        if ub - ua < mp.mpf(10) ** -42:
            break
    return mp.exp((ua + ub) / 2)


# ---------------------------------------------------------------- special functions
def special(fn, args):
    a = [mp.mpf(v) for v in args]
    if fn == "lgamma":
        return mp.log(abs(mp.gamma(a[0]))) if a[0] < 0 else mp.loggamma(a[0])
    if fn == "gamma":
        return mp.gamma(a[0])
    if fn == "erf":
        return mp.erf(a[0])
    if fn == "erfc":
        return mp.erfc(a[0])
    if fn == "erfinv":
        return mp.erfinv(a[0])
    if fn == "erfcinv":
        return mp.erfinv(1 - a[0]) if a[0] > 0.5 else _erfcinv(a[0])
    if fn == "gammainc_lower":  # P(a, x)
        return _P(a[0], a[1])
    if fn == "gammainc_upper":  # Q(a, x)
        return _Q(a[0], a[1])
    if fn == "betainc":  # I_x(a, b); args (x, a, b)
        return _reg_beta(a[1], a[2], a[0])
    if fn == "lbeta":
        return mp.log(mp.beta(a[0], a[1]))
    raise ValueError(fn)


def _erfcinv(y):
    # solve erfc(x) = y for small y, in log space
    lo, hi = mp.mpf(0), mp.mpf(1)
    while mp.erfc(hi) > y:
        hi *= 2
    for _ in range(300):
        m = (lo + hi) / 2
        if mp.erfc(m) > y:
            lo = m
        else:
            hi = m
    return (lo + hi) / 2
