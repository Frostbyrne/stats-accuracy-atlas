"""Record the exact library versions that were tested -> results/versions.json"""
import json, re, subprocess, glob, sys, os
def sh(cmd):
    try:
        return subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=120).stdout
    except Exception:
        return ""
v = {}
py = os.environ.get("PY", ".venv/bin/python")
v["pystdlib"] = sh(f"{py} -c 'import sys; print(sys.version.split()[0])'").strip()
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
v["boost"] = sh("runners/boost/version.sh").strip()
v["gsl"] = sh("runners/gsl/gsl_runner --version").strip()
v["r"] = sh("Rscript -e 'cat(as.character(getRversion()))'").strip()
_jl = os.environ.get("JULIA") or (sh("command -v julia").strip() or os.path.expanduser("~/.local/julia/bin/julia"))
m = re.search(r"Distributions (\S+)", sh(f"JULIA_NUM_THREADS=1 {_jl} --startup-file=no --project=runners/julia runners/julia/version.jl"))
v["julia"] = m.group(1) if m else ""
m = re.search(r"LibreOffice (\S+)", sh("soffice --version"))
v["calc"] = m.group(1) if m else ""
json.dump(v, open(sys.argv[1], "w"), indent=1)
print(v)
