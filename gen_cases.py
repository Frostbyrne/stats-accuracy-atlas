"""Generate test cases + high-precision reference values -> cases.json."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor

import mpmath as mp

import ref

PS = [1e-300, 1e-100, 1e-30, 1e-15, 1e-10, 1e-6, 1e-3, 0.025, 0.1, 0.3, 0.5,
      0.7, 0.9, 0.975, 0.999, 1 - 1e-6, 1 - 1e-10, 1 - 1e-14]

CONT = {
    "normal": [(0, 1), (3, 0.01), (-1e3, 50)],
    "t": [(0.5,), (1,), (2.5,), (10,), (100,), (1e5,)],
    "chi2": [(0.1,), (1,), (2,), (15,), (300,), (1e4,)],
    "gamma": [(0.01, 1), (0.5, 2), (1, 1), (7.5, 0.1), (1000, 1), (1e4, 3)],
    "f": [(1, 1), (2, 50), (5, 10), (30, 3), (100, 1000), (0.5, 0.7)],
    "beta": [(0.01, 0.01), (0.5, 0.5), (2, 3), (50, 0.2), (300, 700), (2000, 2000)],
}
DISC = {
    "binomial": [(10, 0.3), (1000, 0.001), (1000, 0.5), (20000, 0.9)],
    "poisson": [(0.01,), (3,), (100,), (1e5,)],
}


def f2s(v):
    """mpf -> float, or None if not representable as a normal-range double."""
    try:
        f = float(v)
    except (OverflowError, ValueError):
        return None
    if f != f or f in (float("inf"), float("-inf")):
        return None
    if f != 0 and abs(f) < 2.2250738585072014e-308:
        return None
    return f


def cont_cases(args):
    dist, params = args
    out = []
    for q in PS:
        x = f2s(ref.ppf(dist, params, q))
        if x is None:
            continue
        out.append(dict(dist=dist, params=params, fn="ppf", x=q, ref=x))
        c, s = ref.cdf_sf(dist, params, x)  # recompute at the exact double x
        for fn, v in (("cdf", c), ("sf", s)):
            fv = f2s(v)
            if fv is not None and fv > 0:
                out.append(dict(dist=dist, params=params, fn=fn, x=x, ref=fv))
        pv = f2s(ref.pdf(dist, params, x))
        if pv is not None and pv > 0:
            out.append(dict(dist=dist, params=params, fn="pdf", x=x, ref=pv))
    return out


def disc_cases(args):
    dist, params = args
    out = []
    n = params[0]
    if dist == "binomial":
        mean = n * params[1]
        sd = (n * params[1] * (1 - params[1])) ** 0.5
        ks = sorted({0, 1, n - 1, n, *[int(mean + z * sd) for z in (-30, -8, -4, -2, -1, 0, 1, 2, 4, 8, 30)]})
        ks = [k for k in ks if 0 <= k <= n]
    else:
        lam = params[0]
        sd = lam ** 0.5
        ks = sorted({0, 1, 2, 5, 20, *[int(lam + z * sd) for z in (-30, -8, -4, -2, 0, 2, 4, 8, 30, 60)]})
        ks = [k for k in ks if k >= 0]
    for k in ks:
        c, s = ref.cdf_sf(dist, params, k)
        for fn, v in (("cdf", c), ("sf", s), ("pdf", ref.pdf(dist, params, k))):
            fv = f2s(v)
            if fv is not None and fv > 0:
                out.append(dict(dist=dist, params=params, fn=fn, x=k, ref=fv))
    return out


def special_cases(_):
    out = []

    def add(fn, *args):
        v = f2s(ref.special(fn, args))
        if v is not None and v != 0:
            out.append(dict(dist="special", params=list(args), fn=fn, x=None, ref=v))

    for x in [1e-300, 1e-10, 0.1, 0.5, 1, 1.5, 2, 2.5, 3, 10, 100.5, 171.5, 1e5, 1e15, 1e300]:  # x>0: several libraries define lgamma only on x>0
        add("lgamma", x)
    for x in [1e-10, 0.1, 0.5, 1.5, 5, 20.5, 100.25, 170.5, -0.5, -2.5, -20.3]:
        add("gamma", x)
    for x in [1e-300, 1e-10, 1e-3, 0.1, 0.5, 1, 2, 3.5, 5.9, -0.5, -3]:
        add("erf", x)
    for x in [-3, -0.5, 1e-10, 0.1, 0.5, 1, 2, 5, 10, 26, 27.2]:
        add("erfc", x)
    for p in [1e-300, 1e-10, 0.001, 0.1, 0.5, 0.9, 0.999, 1 - 1e-10, -0.5, -0.999999]:
        add("erfinv", p)
    for p in [1e-300, 1e-100, 1e-20, 1e-6, 0.01, 0.5, 1, 1.5, 1.999]:
        add("erfcinv", p)
    for a in [1e-3, 0.5, 1, 5, 30.5, 1e3, 1e4]:
        for xf in [1e-5, 0.1, 0.5, 0.9, 1, 1.1, 2, 10]:
            add("gammainc_lower", a, a * xf)
            add("gammainc_upper", a, a * xf)
    for (a, b) in [(0.01, 0.01), (0.5, 0.5), (1, 1), (2, 7), (30, 0.5), (500, 400), (3000, 5000)]:
        m = a / (a + b)
        for x in [1e-50, 1e-10, 1e-3, m * 0.5, m * 0.9, m, min(m * 1.1, 0.999999), 0.5, 0.99, 1 - 1e-10]:
            if 0 < x < 1:
                add("betainc", x, a, b)
    for (a, b) in [(1e-5, 1), (0.5, 0.5), (3, 4), (100, 200), (1e6, 1e6), (1e-3, 1e8)]:
        add("lbeta", a, b)
    return out


def run_job(job):
    import os, time, hashlib
    fname, args = job
    key = hashlib.md5(json.dumps([fname, args]).encode()).hexdigest()[:12]
    path = f"cache/{fname}-{key}.json"
    if os.path.exists(path):
        return json.load(open(path))
    t = time.time()
    res = globals()[fname](args)
    json.dump(res, open(path, "w"))
    print(f"{time.time()-t:7.1f}s {fname} {args} -> {len(res)}", flush=True)
    return res


if __name__ == "__main__":
    import os
    os.makedirs("cache", exist_ok=True)
    jobs = [("cont_cases", (d, list(p))) for d, ps in CONT.items() for p in ps]
    jobs += [("disc_cases", (d, list(p))) for d, ps in DISC.items() for p in ps]
    jobs += [("special_cases", None)]
    cases = []
    with ProcessPoolExecutor() as ex:
        for res in ex.map(run_job, jobs):
            cases.extend(res)
    for i, c in enumerate(cases):
        c["id"] = i
    json.dump(cases, open(sys.argv[1] if len(sys.argv) > 1 else "cases.json", "w"))
    print(len(cases), "cases")
