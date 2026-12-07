# Minimal reproductions of the headline findings

Each file in this directory reproduces one row of the "Headline findings" tables in the
[top-level README](../README.md). It uses only the library concerned, pinned to the exact
version named there, and makes one library call. It does not depend on the benchmark harness,
`cases.json` or any shared helper code.

Every repro prints one line:

```
<library> <version> | <call> | returned: <value> | true: <value> | rel.err: <e> | PASS-BUG-PRESENT
```

- **PASS-BUG-PRESENT** means the bug still reproduces: the call returned NaN or ±Inf, or a
  relative error above the threshold in the file. The threshold is 1e-8 (the benchmark's "wrong"
  cutoff) except for `statrs/erf-half`, where it is 1e-12 (the "degraded" cutoff).
- **FAIL-NOT-REPRODUCED** means the library returned an accurate value.

"True" values are hard-coded to 17 significant digits. [`truth.py`](truth.py) recomputes each one
from first principles with mpmath at 60 digits, using the exact double inputs, and checks it
against the literal in the repro file.

## Run everything

```sh
python repros/truth.py          # needs mpmath; checks every hard-coded true value
bash repros/run_all.sh          # builds and runs all repros, writes repros/RESULTS.md
```

`run_all.sh` needs Node ≥ 18 with npm, Rust (cargo), Go ≥ 1.24, a JDK ≥ 11, a .NET 10 SDK and
curl. It exits non-zero unless every repro prints PASS-BUG-PRESENT. Build and run output goes to
`repros/run.log`. CI runs it through [`.github/workflows/repros.yml`](../.github/workflows/repros.yml)
on manual dispatch and on pushes that touch `repros/`. The workflow puts `RESULTS.md` in the job
summary and uploads it as an artifact.

## The repros

### Failures at ordinary inputs

| File | Library | Bug |
|---|---|---|
| [`statrs/chi2-pdf-inf.rs`](statrs/chi2-pdf-inf.rs) | statrs 0.19.1 | `ChiSquared::new(300).pdf(144.62102882497086)` returns inf; true 5.434e-16 |
| [`statrs/fisher-pdf-nan.rs`](statrs/fisher-pdf-nan.rs) | statrs 0.19.1 | `FisherSnedecor::new(30, 3).pdf(2718399561.4276676)` returns NaN; true 5.514e-24 |
| [`statrs/erf-half.rs`](statrs/erf-half.rs) | statrs 0.19.1 | `erf(0.5)` has ~1e-10 relative error, like every \|x\| ≥ 0.5 (fixed on main in #412, not yet released) |
| [`jstat/poisson-cdf-nan.js`](jstat/poisson-cdf-nan.js) | jStat 1.9.6 | `jStat.poisson.cdf(180, 100)` returns NaN; true 1 − 2.25e-13 |
| [`jstat/binomial-pdf-nan.js`](jstat/binomial-pdf-nan.js) | jStat 1.9.6 | `jStat.binomial.pdf(17660, 20000, 0.9)` returns NaN; true 4.417e-16 |
| [`jstat/beta-inv-median.js`](jstat/beta-inv-median.js) | jStat 1.9.6 | `jStat.beta.inv(0.5, 0.01, 0.01)` returns 0.49999993; the median of a symmetric beta is exactly 0.5 |
| [`jstat/chisquare-inv-tail.js`](jstat/chisquare-inv-tail.js) | jStat 1.9.6 | `jStat.chisquare.inv(1e-15, 15)` returns 0.0499; true 0.0717 |
| [`stdlib-js/gamma-cdf-large-shape.js`](stdlib-js/gamma-cdf-large-shape.js) | @stdlib/stats-base-dists 0.3.1 | `gamma.cdf(1016.3382513786677, 1000, 1)` returns 0.69395; true 0.70000 (upstream #16533) |
| [`mathnet/gamma-cdf-zero.cs`](mathnet/gamma-cdf-zero.cs) | Math.NET Numerics 5.0.0 | `new Gamma(0.01, 1).CumulativeDistribution(1.8309524563808333e-16)` (70th percentile) returns 0; true 0.7 |
| [`mathnet/chisquared-cdf-zero.cs`](mathnet/chisquared-cdf-zero.cs) | Math.NET Numerics 5.0.0 | `new ChiSquared(0.1).CumulativeDistribution(1.1689264114573042e-20)` returns 0; true 0.1 |
| [`commons-math3/GammaDensityZero.java`](commons-math3/GammaDensityZero.java) | Commons Math 3.6.1 | `new GammaDistribution(0.01, 1).density(1.8309524563808333e-16)` returns 0; true 3.823e13 |

### Tail failures (p-values and quantiles between 1e-30 and 1e-6)

| File | Library | Bug |
|---|---|---|
| [`gonum/studentst-quantile-tail.go`](gonum/studentst-quantile-tail.go) | Gonum v0.17.0 | `StudentsT{Mu: 0, Sigma: 1, Nu: 1e5}.Quantile(1e-30)` returns −3.0e10; true −11.468 |
| [`commons-math3/TInverseTail.java`](commons-math3/TInverseTail.java) | Commons Math 3.6.1 | `new TDistribution(1e5).inverseCumulativeProbability(1e-30)` returns −5.0e14; true −11.468 |
| [`statrs/studentst-inv-cdf-tail.rs`](statrs/studentst-inv-cdf-tail.rs) | statrs 0.19.1 | `StudentsT::new(0, 1, 0.5).inverse_cdf(1e-15)` returns −7.05e7; true −1.028e29 |
| [`statrs/gamma-inv-cdf-tail.rs`](statrs/gamma-inv-cdf-tail.rs) | statrs 0.19.1 | `Gamma::new(1, 1).inverse_cdf(1e-30)` returns 9.3e-10; true 1e-30 |
| [`go-math/erfcinv-inf.go`](go-math/erfcinv-inf.go) | Go standard library `math` | `math.Erfcinv(1e-20)` returns +Inf; true 6.6016 |
| [`commons-math3/ErfcInvInf.java`](commons-math3/ErfcInvInf.java) | Commons Math 3.6.1 | `Erf.erfcInv(1e-20)` returns Infinity; true 6.6016 |
| [`stdlib-js/normal-quantile-tail.js`](stdlib-js/normal-quantile-tail.js) | @stdlib/stats-base-dists 0.3.1 | `normal.quantile(1e-30, 0, 1)` returns −Infinity; true −11.464 |
| [`commons-math3/NormalInverseTail.java`](commons-math3/NormalInverseTail.java) | Commons Math 3.6.1 | `new NormalDistribution(0, 1).inverseCumulativeProbability(1e-30)` returns −Infinity; true −11.464 |
| [`simple-statistics/probit-tail.js`](simple-statistics/probit-tail.js) | simple-statistics 8.0.0 | `probit(1e-30)` returns −Infinity; true −11.464 |
| [`jstat/normal-inv-tail.js`](jstat/normal-inv-tail.js) | jStat 1.9.6 | `jStat.normal.inv(1e-30, 0, 1)` returns −11.370; true −11.464 |
| [`gonum/poisson-survival-zero.go`](gonum/poisson-survival-zero.go) | Gonum v0.17.0 | `Poisson{Lambda: 0.01}.Survival(6)` = P(X > 6) returns 0; true 1.97e-18 |

Parameterizations follow each library's own API. statrs and Math.NET `Gamma(shape, rate)`,
Commons Math `GammaDistribution(shape, scale)`, and stdlib-js `gamma.cdf(x, alpha, beta=rate)`
all have unit scale here.

## Run a single repro

| Library | Directory | Command (run inside the directory) |
|---|---|---|
| jStat, stdlib-js, simple-statistics | `jstat/`, `stdlib-js/`, `simple-statistics/` | `npm ci && node <slug>.js` |
| statrs | `statrs/` | `cargo run --release --quiet --bin <slug>` |
| Gonum | `gonum/` | `go run <slug>.go` |
| Go `math` | `go-math/` | `go run erfcinv-inf.go` (the result depends on your Go toolchain version) |
| Commons Math 3 | `commons-math3/` | `curl -sfLO https://repo1.maven.org/maven2/org/apache/commons/commons-math3/3.6.1/commons-math3-3.6.1.jar && javac -cp commons-math3-3.6.1.jar -d . <Class>.java && java -cp commons-math3-3.6.1.jar:. <Class>` |
| Math.NET Numerics | `mathnet/` | `dotnet run <slug>.cs` (a .NET 10 file-based app; the `#:package` line pins MathNet.Numerics 5.0.0) |

Versions are pinned exactly: npm `package.json` and lockfiles, `statrs = "=0.19.1"` in
`Cargo.toml` plus `Cargo.lock`, `go.mod`/`go.sum`, the Maven Central jar with a SHA-256 check in
`run_all.sh`, and `#:package MathNet.Numerics@5.0.0`. The JavaScript, Go, Java and .NET repros
print the version they actually loaded at run time. The statrs repros print the pinned version.

### LibreOffice Calc (headless)

`libreoffice-calc/*.py` evaluate one cell formula each with headless LibreOffice (`calc_eval.py` writes
a one-cell flat ODS file, lets Calc compute it, and reads the stored value back):
`F.INV(1e-15;1;1)` (returns 1.1e-16, true 2.47e-30), `T.INV(1e-30;100000)` (returns −50000, true −11.468)
and `F.DIST(2.47e-30;1;1;1)` (returns 0, true 1e-15). They require `soffice` on PATH.
