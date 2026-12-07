"""cases.json -> cases.tsv (id, dist, fn, x, params) for the Java/C# runners."""
import json, sys
with open(sys.argv[2], "w") as f:
    for c in json.load(open(sys.argv[1])):
        x = "" if c["x"] is None else repr(float(c["x"]))
        f.write(f"{c['id']}\t{c['dist']}\t{c['fn']}\t{x}\t{','.join(repr(float(v)) for v in c['params'])}\n")
