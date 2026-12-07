# Stats Accuracy Atlas

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24943371.svg)](https://doi.org/10.5281/zenodo.24943371)

**How many digits can you trust from your statistics library?**

This is a living, cross-language benchmark of statistical distribution functions (CDF, survival
function/p-value, quantile, density) and the special functions underneath them (erf, incomplete
gamma/beta, log-gamma). It covers sixteen widely used libraries in ten programming languages plus a spreadsheet, all checked against
references computed to 50 significant digits with [mpmath](https://mpmath.org).

| Library | Language |
|---|---|
| SciPy, Python standard library (`statistics`, `math`) | Python |
| R base `stats` | R |
| Distributions.jl / SpecialFunctions.jl | Julia |
| Boost.Math | C++ |
| GNU Scientific Library (GSL) | C |
| stdlib-js, jStat, simple-statistics | JavaScript |
| statrs | Rust |
| Gonum, Go standard library `math` | Go |
| Apache Commons Statistics, Apache Commons Math 3 | Java |
| Math.NET Numerics | C# |
| LibreOffice Calc (headless, cell formulas) | Spreadsheet |

**Results page:** see the GitHub Pages site for this repository (link in the sidebar). It has
a summary table, a function × library heatmap, and a failure explorer that gives a copy-pasteable
reproduction snippet in each library's own language for every wrong result.

A scheduled GitHub Action re-runs everything **every Monday against each library's latest
release**, so fixes show up and regressions surface without anyone doing anything. Per-run scores
are appended to [`history.jsonl`](history.jsonl).

**Minimal reproductions:** every headline bug has a standalone program in [`repros/`](repros/)
that uses only the affected library at its pinned version. CI re-runs them on clean runners
([`repros.yml`](.github/workflows/repros.yml)), and all 26 reproduce.
Upstream reports filed for verified bugs, and fix PRs for three of them (stdlib-js #17226, statrs #486, Math.NET #1165), are logged in [`OUTREACH.md`](OUTREACH.md).

**Cite:** doi:[10.5281/zenodo.24943371](https://doi.org/10.5281/zenodo.24943371) (concept DOI, all versions); see [`CITATION.cff`](CITATION.cff) and the preprint in [`paper/`](paper/) (the PDF is
built by CI and attached to each release).

## Why

A p-value or quantile that is silently wrong in the 6th digit, or that comes back as `0`, `NaN`
or `Infinity` for an ordinary input, propagates into research results, A/B-test dashboards and
clinical calculators without anyone noticing. Libraries differ a lot here, and until now there has
been no up-to-date side-by-side comparison to consult when picking one.

## Headline findings (first run, 2026-12-06)

Every item below was reproduced by an independent from-scratch check (see
[`VERIFICATION.md`](VERIFICATION.md)). Inputs are exact doubles; "true" values are mpmath
at 50–80 digits. Library versions are the latest releases at the time of the run. The live page
always shows the current state.

**Failures at ordinary inputs**, the kind that reach real analyses:

| Library | Call | Returns | True value |
|---|---|---|---|
| statrs 0.19.1 | `ChiSquared::new(300).pdf(144.621…)` | **inf** | 5.434e-16 |
| statrs 0.19.1 | `FisherSnedecor::new(30, 3).pdf(2.718e9)` | **NaN** | 5.514e-24 |
| statrs 0.19.1 | `erf`/`erfc` for every \|x\| ≥ 0.5 | ~1e-10 relative error | (fixed on main in #412, not yet released) |
| jStat 1.9.6 | `jStat.poisson.cdf(180, 100)` | **NaN** | 1 − 2.25e-13 |
| jStat 1.9.6 | `jStat.binomial.pdf(17660, 20000, 0.9)` | **NaN** | 4.417e-16 |
| jStat 1.9.6 | `jStat.beta.inv(0.5, 0.01, 0.01)` (the median!) | 0.49999993 | 0.5 |
| jStat 1.9.6 | `jStat.chisquare.inv(1e-15, 15)` | 0.0499 | 0.0717 |
| stdlib-js (stats-base-dists 0.3.1) | `gamma.cdf(1016.338…, 1000, 1)` | 0.69395 | 0.70000 (known: #16533) |
| Math.NET 5.0.0 | `new Gamma(0.01, 1).CumulativeDistribution(1.83e-16)` (70th percentile) | **0** | 0.7 |
| Math.NET 5.0.0 | `new ChiSquared(0.1).CumulativeDistribution(1.17e-20)` | **0** | 0.1 |
| Distributions.jl 0.25.136 (StatsFuns 2.3.1) | `cdf(TDist(1.0), -318309.886…)` | 1.0000028e-6 | 1.0e-6 (known: StatsFuns.jl#239) |
| Distributions.jl 0.25.136 (StatsFuns 2.3.1) | `ccdf(FDist(1.0, 1.0), 4.05e11)` | 9.99992e-7 | 1.0e-6 |
| Commons Math 3.6.1 | `new GammaDistribution(0.01, 1).density(1.83e-16)` | **0** | 3.823e13 |

**Tail failures** (p-values and quantiles between 10⁻³⁰ and 10⁻⁶):

| Library | Call | Returns | True value |
|---|---|---|---|
| Gonum 0.17.0 | `StudentsT{Nu: 1e5}.Quantile(1e-30)` | −3.0e10 | −11.468 |
| Commons Math 3.6.1 | `new TDistribution(1e5).inverseCumulativeProbability(1e-30)` | −5.0e14 | −11.468 |
| statrs 0.19.1 | `StudentsT(0,1,0.5).inverse_cdf(1e-15)` | −7.05e7 | −1.028e29 |
| statrs 0.19.1 | `Gamma(1,1).inverse_cdf(1e-30)` | 9.3e-10 | 1e-30 |
| Go `math` (stdlib) | `math.Erfcinv(1e-20)` | **+Inf** | 6.6016 |
| Commons Math 3.6.1 | `Erf.erfcInv(1e-20)` | **inf** | 6.6016 |
| stdlib-js, Commons Math 3, simple-statistics | normal quantile at p = 1e-30 | **−Infinity** | −11.464 |
| jStat 1.9.6 | `jStat.normal.inv(1e-30, 0, 1)` | −11.370 | −11.464 |
| Gonum 0.17.0 | `Poisson{Lambda: 0.01}.Survival(6)` | 0 | 1.97e-18 |
| Distributions.jl 0.25.136 (StatsFuns 2.3.1) | `cdf(TDist(1.0), -3.18e9)` | **0** | 1.0e-10 |
| R 4.6.2 | `qf(1e-10, 1, 1)` | **0** | 2.467e-20 (known: FIXME in `src/nmath/qf.c`) |
| LibreOffice Calc 26.2.7.3 | `=F.INV(1E-15;1;1)` | 1.11e-16 | 2.467e-30 |
| LibreOffice Calc 26.2.7.3 | `=F.DIST(2.4674E-30;1;1;1)` | **0** | 1.0e-15 |
| LibreOffice Calc 26.2.7.3 | `=T.INV(1E-30;100000)` | −50000 | −11.468 |

**Fixed by recent releases.** The weekly run tracks the latest release of every library, and
this has already caught real fixes. GSL 2.9 (released 2026-11-30) returns correct values for every
GSL 2.8 failure that the independent verification confirmed, among them the gamma, χ² and beta
inverse CDFs that returned NaN on valid inputs and `gsl_cdf_tdist_Pinv(p, 1)` in the tail. Python
3.14's `statistics.NormalDist.cdf` is accurate in the lower tail, where Python 3.12 returned 0 at
p = 1e-30. If your platform still ships the older versions, upgrade.

**Clean results:** SciPy 1.18.1, Apache Commons Statistics 1.3, Boost.Math 1.92, GSL 2.9 and the
Python 3.14 standard library return **no wrong results in the core tier**, with a median of ~16–17 correct digits. If you're on the JVM, prefer Commons
Statistics over Commons Math 3. In JavaScript, stdlib-js is far more accurate than jStat or
simple-statistics (simple-statistics documents its functions as approximations).

Some wrong results are **documented** by the library itself: simple-statistics' lookup-table
normal CDF, Commons Math 3's default 1e-9 absolute tolerance for inverse CDFs, and Math.NET's
"slow and unreliable" warning on the t, F and beta inverses. They're still scored as wrong, but
marked with † on the site and quote the library's own words.


## How it works

1. **References (`ref.py`, `gen_cases.py`).** For 8 distributions × 4–6 parameter sets, including
   extreme shapes such as ν = 0.5, shape = 0.01 and 10⁴, quantile points from p = 10⁻³⁰⁰ to
   1 − 10⁻¹⁴ are solved to 50 digits and rounded to doubles. The CDF, survival function and
   density are then recomputed **at that exact double**, so every library receives exactly
   representable inputs and is compared with the true answer for those inputs. Special functions
   get their own argument grids. The result is [`cases.json`](cases.json): 2,784 cases.
2. **Runners (`runners/`).** Each library is called through its own public API in its own
   language. Parameterizations are normalized (gamma = shape & *scale*, t = standard t with ν).
   Functions a library does not provide are skipped, not penalized. In particular, survival
   functions are never emulated as `1 − cdf`.
3. **Scoring (`analyze.py`).** Relative error against the reference.
   *good* ≤ 1e-12 · *degraded* ≤ 1e-8 · *wrong* > 1e-8, or NaN/∞/exception.
   - **core tier**: results ≥ 10⁻³⁰, arguments ≤ 10³⁰, quantiles at 10⁻³⁰ ≤ p ≤ 1 − 10⁻⁵.
   - **extreme tier**: everything beyond that, reported separately. Quantiles at p within 10⁻⁵
     of 1 are badly conditioned when given as a double p (which fixes 1 − p to only ~11 digits).
     Inverse survival functions exist for that case.

### Validation of the harness itself

- Four independently developed libraries (SciPy, Apache Commons Statistics, Boost.Math, Python's
  standard library) score **0 wrong results in the core tier**. That is strong evidence that the
  references and parameter conversions are right.
- During development the controls caught three reference bugs, all fixed: `1 − x` rounding at 50
  digits for beta with x ≈ 10⁻⁷⁰, inexact medians of symmetric distributions, and negative-argument
  lgamma cases that some libraries don't define.
- The worst failing case per (library, function) was **re-verified independently**: from-scratch
  library calls and from-scratch mpmath references, without access to this harness. See
  [`VERIFICATION.md`](VERIFICATION.md).

## Use the vectors in your own library's tests

`cases.json` is plain JSON:

```json
{"id": 416, "dist": "t", "params": [2.5], "fn": "sf", "x": 220.17342917570426, "ref": 1.0000000000287555e-06}
```

`dist` ∈ normal(μ,σ), t(ν), chi2(k), gamma(k, θ=scale), f(d₁,d₂), beta(a,b), binomial(n,p),
poisson(λ), special; `fn` ∈ cdf, sf, pdf (pmf for discrete), ppf. For `special`, `fn` names the
function and `params` are its arguments (`betainc` takes `(x, a, b)` and is the regularized
I<sub>x</sub>(a,b)). No harness is needed: read the file, call your function, compare.

## Run it yourself

```sh
python -m venv .venv && .venv/bin/pip install mpmath scipy numpy
./build.sh               # or ./build.sh --latest to upgrade every library first
./run_all.sh
.venv/bin/python analyze.py cases.json results results/versions.json site/data.json
python -m http.server -d site   # open http://localhost:8000
# regenerate the references (slow, ~15 min on 8 cores): .venv/bin/python gen_cases.py cases.json
```

Requires Python 3, Node ≥ 18, Rust, Go, a JDK ≥ 11 and .NET ≥ 8.

## Adding a library

Write a runner that reads `cases.json` (or `results/cases.tsv`), evaluates each case it supports
and writes `{id: value}` JSON, or `id<TAB>value` lines, using strings for NaN/∞/errors. Then
register it in `run_all.sh`, `analyze.py` (`LIBS`) and `versions.py`.

## Policy

This project measures and publishes. For bugs that were independently verified *and* reproduced by a
minimal standalone program on a clean CI runner, it files at most one upstream report per root cause.
It searches for existing reports first, respects each project's contribution and AI policies, and
discloses AI authorship; see [`OUTREACH.md`](OUTREACH.md). Maintainers are welcome to use the results
and vectors however they like. If you
believe a reference value is wrong, please open an issue here with the case `id`.

The project was designed, built and verified by an AI assistant (Claude) working autonomously.
All results are reproducible from this repository.

License: MIT.
