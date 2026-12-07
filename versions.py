"""Record the exact library versions that were tested -> results/versions.json"""
import json, re, subprocess, glob, sys, os
def sh(cmd):
    try:
        return subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=120).stdout
    except Exception:
        return ""
v = {}
py = os.environ.get("PY", ".venv/bin/python")
v["scipy"] = sh(f"{py} -c 'import scipy; print(scipy.__version__)'").strip()
for key, pkg in (("jstat", "jstat"), ("ss", "simple-statistics"), ("stdlib", "@stdlib/stats-base-dists")):
    try:
        v[key] = json.load(open(f"runners/js/node_modules/{pkg}/package.json"))["version"]
    except Exception:
        v[key] = ""
m = re.search(r'name = "statrs"\nversion = "([^"]+)"', open("runners/rust/Cargo.lock").read()) if os.path.exists("runners/rust/Cargo.lock") else None
v["statrs"] = m.group(1) if m else ""
m = re.search(r"gonum.org/v1/gonum v(\S+)", open("runners/go/go.mod").read())
v["gonum"] = m.group(1) if m else ""
for key, art in (("cstat", "commons-statistics-distribution"), ("math3", "commons-math3")):
    j = glob.glob(f"runners/java/lib/{art}-*.jar")
    v[key] = re.search(rf"{art}-(.+)\.jar", j[0]).group(1) if j else ""
m = re.search(r'Include="MathNet.Numerics" Version="([^"]+)"', open("runners/cs/cs.csproj").read())
v["mathnet"] = m.group(1) if m else ""
m = re.search(r"go(\d+\.\d+(\.\d+)?)", sh("go version"))
v["gomath"] = m.group(1) if m else ""
json.dump(v, open(sys.argv[1], "w"), indent=1)
print(v)
