"""Usage: run_pystdlib.py cases.json out.json  (Python standard library: statistics.NormalDist + math)"""
import json, math, statistics, sys

SPEC = {"lgamma": math.lgamma, "gamma": math.gamma, "erf": math.erf, "erfc": math.erfc}
out = {}
for c in json.load(open(sys.argv[1])):
    try:
        if c["dist"] == "special":
            f = SPEC.get(c["fn"])
            if f is None:
                continue
            v = f(*c["params"])
        elif c["dist"] == "normal":
            d = statistics.NormalDist(*c["params"])
            f = {"cdf": d.cdf, "pdf": d.pdf, "ppf": d.inv_cdf}.get(c["fn"])
            if f is None:
                continue
            v = f(c["x"])
        else:
            continue
        v = float(v)
        out[c["id"]] = v if math.isfinite(v) else str(v)
    except Exception as e:  # noqa: BLE001 — per-case isolation
        out[c["id"]] = "ERR:" + type(e).__name__ + " " + str(e)
json.dump(out, open(sys.argv[2], "w"))
