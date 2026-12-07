"""Score every library against the reference -> site/data.json

Usage: analyze.py cases.json results/ versions.json site/data.json
"""
import json
import math
import os
import sys

LIBS = [  # (key, display name, language, result file)
    ("scipy", "SciPy", "Python", "scipy.json"),
    ("pystdlib", "Python stdlib (statistics, math)", "Python", "pystdlib.json"),
    ("stdlib", "stdlib-js", "JavaScript", "stdlib.json"),
    ("jstat", "jStat", "JavaScript", "jstat.json"),
    ("ss", "simple-statistics", "JavaScript", "ss.json"),
    ("statrs", "statrs", "Rust", "statrs.json"),
    ("gonum", "Gonum", "Go", "gonum.json"),
    ("gomath", "Go math (stdlib)", "Go", "gomath.json"),
    ("r", "R (stats)", "R", "r.json"),
    ("julia", "Distributions.jl", "Julia", "julia.json"),
    ("boost", "Boost.Math", "C++", "boost.json"),
    ("gsl", "GSL", "C", "gsl.json"),
    ("calc", "LibreOffice Calc", "Spreadsheet", "calc.json"),
    ("cstat", "Commons Statistics", "Java", "cstat.tsv"),
    ("math3", "Commons Math 3", "Java", "math3.tsv"),
    ("mathnet", "Math.NET Numerics", "C#", "mathnet.tsv"),
]
GOOD, WARN = 1e-12, 1e-8

# Wrong results that the library itself documents as approximate/unsupported (verified against the
# library's own docs/source). Still scored as wrong, but labelled so nobody reads them as hidden bugs.
_M3 = ("Commons Math 3 inverse CDFs use a Brent solver with a documented default absolute accuracy of 1e-9 "
       "(constructor argument inverseCumAccuracy); tighter settings return the correct value.")
_MN = "Math.NET docs: \"WARNING: currently not an explicit implementation, hence slow and unreliable.\""
NOTES = {
    ("ss", "normal.cdf"): "Documented: cumulativeStdNormalProbability is a 4-decimal lookup table.",
    ("ss", "special.erf"): "Documented as a numerical approximation (~1.2e-7 absolute error); relative error is large near 0.",
    ("ss", "special.erfinv"): "Documented as the inverse of the approximate errorFunction.",
    ("math3", "beta.ppf"): _M3, ("math3", "gamma.ppf"): _M3, ("math3", "chi2.ppf"): _M3, ("math3", "f.ppf"): _M3,
    ("mathnet", "t.ppf"): _MN, ("mathnet", "f.ppf"): _MN, ("mathnet", "beta.ppf"): _MN,
}
_SG = "Known upstream: stdlib-js issue #16533 (incomplete gamma for large shape; fix proposed in #16534). One root cause behind all stdlib gamma/chi2/poisson errors here."
for _g in ("special.gammainc_lower", "special.gammainc_upper", "gamma.cdf", "gamma.ppf", "chi2.cdf", "chi2.ppf", "poisson.cdf"):
    NOTES[("stdlib", _g)] = _SG


def load(path):
    if path.endswith(".tsv"):
        out = {}
        for line in open(path):
            k, v = line.rstrip("\n").split("\t", 1)
            try:
                f = float(v)
                out[k] = f if math.isfinite(f) else v
            except ValueError:
                out[k] = v
        return out
    return json.load(open(path))


def tier(c):
    x, ref = c["x"], c["ref"]
    if c["fn"] == "ppf":
        # 1-x < 1e-5: the double p fixes the tail probability 1-p to only ~1e-11, an ill-conditioned regime
        # for which libraries provide inverse-survival functions; scored as extreme.
        # ref == 0 away from the median: the true quantile underflows the double range
        if x < 1e-30 or 1 - x < 1e-5 or abs(ref) > 1e30 or (ref == 0 and x != 0.5) or (ref != 0 and abs(ref) < 1e-30):
            return "extreme"
    elif c["dist"] != "special":
        if ref < 1e-30 or (x is not None and abs(x) > 1e30) or (x is not None and x != 0 and abs(x) < 1e-30):
            return "extreme"
    else:
        if any(abs(v) > 1e30 or (v != 0 and abs(v) < 1e-30) for v in c["params"]) or abs(ref) > 1e300 or abs(ref) < 1e-30:
            return "extreme"
    return "core"


def relerr(got, ref):
    if isinstance(got, str):
        return math.inf
    if ref == 0:
        return abs(got)
    return abs(got - ref) / abs(ref)


def grade(e):
    if e <= GOOD:
        return "good"
    if e <= WARN:
        return "warn"
    return "bad"


def digits(e):
    return 17.0 if e <= 1e-17 else max(0.0, -math.log10(e)) if math.isfinite(e) else 0.0


def main():
    cases = json.load(open(sys.argv[1]))
    for c in cases:
        c["tier"] = tier(c)
    rdir = sys.argv[2]
    versions = json.load(open(sys.argv[3])) if os.path.exists(sys.argv[3]) else {}
    libs = []
    for key, name, lang, fname in LIBS:
        path = os.path.join(rdir, fname)
        if not os.path.exists(path):
            continue
        res = load(path)
        rows = []
        for c in cases:
            k = str(c["id"])
            if k not in res:
                continue
            got = res[k]
            e = relerr(got, c["ref"])
            rows.append({"id": c["id"], "got": got, "err": e, "grade": grade(e), "tier": c["tier"]})
        libs.append({"key": key, "name": name, "lang": lang, "version": versions.get(key, ""), "rows": rows})

    # Aggregate by (dist, fn) group
    groups = sorted({(c["dist"], c["fn"]) for c in cases})
    byid = {c["id"]: c for c in cases}
    summary = []
    for L in libs:
        g = {}
        for r in L["rows"]:
            c = byid[r["id"]]
            key = f'{c["dist"]}.{c["fn"]}'
            s = g.setdefault(key, {"core": [0, 0, 0], "extreme": [0, 0, 0], "worst": None})
            s[r["tier"]][["good", "warn", "bad"].index(r["grade"])] += 1
            if r["tier"] == "core" and (s["worst"] is None or r["err"] > s["worst"][1]):
                s["worst"] = [r["id"], r["err"]]
        for s in g.values():  # JSON has no Infinity: non-finite error -> null
            if s["worst"] and not math.isfinite(s["worst"][1]):
                s["worst"][1] = None
        core = [r for r in L["rows"] if r["tier"] == "core"]
        ext = [r for r in L["rows"] if r["tier"] == "extreme"]
        summary.append({
            "key": L["key"], "name": L["name"], "lang": L["lang"], "version": L["version"],
            "n_core": len(core), "n_extreme": len(ext),
            "core_good": sum(r["grade"] == "good" for r in core),
            "core_bad": sum(r["grade"] == "bad" for r in core),
            "ext_good": sum(r["grade"] == "good" for r in ext),
            "median_digits": sorted(digits(r["err"]) for r in core)[len(core) // 2] if core else None,
            "groups": g,
            "notes": {grp: n for (lk, grp), n in NOTES.items() if lk == L["key"]},
        })

    # failing cases (core first, then extreme), with library output
    failures = {}
    for L in libs:
        bad = [r for r in L["rows"] if r["grade"] == "bad"]
        bad.sort(key=lambda r: (r["tier"] != "core", -r["err"] if math.isfinite(r["err"]) else -1e308))
        failures[L["key"]] = [{"id": r["id"], "got": r["got"], "err": r["err"] if math.isfinite(r["err"]) else None,
                               "tier": r["tier"]} for r in bad]

    out = {
        "generated": os.environ.get("RUN_DATE", ""),
        "repo": os.environ.get("REPO_URL", ""),
        "thresholds": {"good": GOOD, "warn": WARN},
        "groups": [f"{d}.{f}" for d, f in groups],
        "cases": [{k: c[k] for k in ("id", "dist", "params", "fn", "x", "ref", "tier")} for c in cases],
        "libs": summary,
        "failures": failures,
    }
    os.makedirs(os.path.dirname(sys.argv[4]) or ".", exist_ok=True)
    json.dump(out, open(sys.argv[4], "w"), separators=(",", ":"), allow_nan=False)
    for s in summary:
        print(f'{s["name"]:20s} {s["version"]:10s} core {s["core_good"]:4d}/{s["n_core"]:4d} good, {s["core_bad"]:3d} bad | '
              f'extreme {s["ext_good"]}/{s["n_extreme"]} | median digits {s["median_digits"]}')


if __name__ == "__main__":
    main()
