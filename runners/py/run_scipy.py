"""Usage: run_scipy.py cases.json out.json  (control: SciPy)"""
import json, sys, math
import scipy.stats as st, scipy.special as sp

def dist(c):
    p = c["params"]; d = c["dist"]
    return {"normal": lambda: st.norm(p[0], p[1]), "t": lambda: st.t(p[0]), "chi2": lambda: st.chi2(p[0]),
            "gamma": lambda: st.gamma(p[0], scale=p[1]), "f": lambda: st.f(p[0], p[1]), "beta": lambda: st.beta(p[0], p[1]),
            "binomial": lambda: st.binom(int(p[0]), p[1]), "poisson": lambda: st.poisson(p[0])}[d]()

SPEC = {"lgamma": sp.gammaln, "gamma": sp.gamma, "erf": sp.erf, "erfc": sp.erfc, "erfinv": sp.erfinv, "erfcinv": sp.erfcinv,
        "gammainc_lower": sp.gammainc, "gammainc_upper": sp.gammaincc, "betainc": lambda x, a, b: sp.betainc(a, b, x), "lbeta": sp.betaln}
out = {}
for c in json.load(open(sys.argv[1])):
    try:
        if c["dist"] == "special":
            v = SPEC[c["fn"]](*c["params"])
        else:
            d = dist(c); x = c["x"]
            disc = c["dist"] in ("binomial", "poisson")
            v = {"cdf": d.cdf, "sf": d.sf, "pdf": d.pmf if disc else d.pdf, "ppf": d.ppf}[c["fn"]](x)
        v = float(v)
        out[c["id"]] = v if math.isfinite(v) else str(v)
    except Exception as e:
        out[c["id"]] = "ERR:" + str(e)
json.dump(out, open(sys.argv[2], "w"))
