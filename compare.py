"""Usage: compare.py cases.json name=results.json ... -> summary + bad.json"""
import json, sys, math, collections
cases = {c["id"]: c for c in json.load(open(sys.argv[1]))}
TH = 1e-9  # flag threshold on relative error (double precision ~1e-16)
report = {}
for arg in sys.argv[2:]:
    name, path = arg.split("=")
    if path.endswith(".tsv"):
        res = {}
        for line in open(path):
            k, v = line.rstrip("\n").split("\t", 1)
            try:
                res[k] = float(v)
                if res[k] != res[k] or abs(res[k]) == math.inf:
                    res[k] = v
            except ValueError:
                res[k] = v
    else:
        res = json.load(open(path))
    rows = []
    for k, v in res.items():
        c = cases[int(k)]
        ref = c["ref"]
        if isinstance(v, str):
            err = math.inf
        else:
            err = abs(v - ref) / abs(ref) if ref != 0 else abs(v)
        rows.append(dict(c, got=v, relerr=err))
    bad = sorted([r for r in rows if not (r["relerr"] <= TH)], key=lambda r: -r["relerr"] if r["relerr"] == r["relerr"] else 0)
    report[name] = bad
    print(f"\n=== {name}: {len(rows)} evaluated, {len(bad)} with relerr > {TH:g}")
    by = collections.Counter((r["dist"], r["fn"]) for r in bad)
    for (d, f), n in sorted(by.items()):
        worst = max((r for r in bad if r["dist"] == d and r["fn"] == f), key=lambda r: r["relerr"])
        print(f"  {d:9s} {f:15s} n={n:3d}  worst: params={worst['params']} x={worst['x']} ref={worst['ref']:.6g} got={worst['got']} rel={worst['relerr']:.2g}")
json.dump(report, open("bad.json", "w"), indent=1, default=str)
