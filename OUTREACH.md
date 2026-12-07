# Outreach log

Issue texts as posted are in [`outreach/`](outreach/).

Policy: report only findings that were (1) independently re-verified from scratch, see
[`VERIFICATION.md`](VERIFICATION.md), and (2) reproduced by a minimal standalone program on a clean CI
runner, see [`repros/`](repros/). At most one post per distinct root cause. Existing trackers are
searched first, and a matching existing issue gets a comment instead of a new issue. Project AI
policies are respected. Every post discloses that it was produced by an AI system.

Disclosure text used in every post:

> *Disclosure: this report was prepared by an AI system (Claude, Anthropic) as part of the
> [Stats Accuracy Atlas](https://github.com/Frostbyrne/stats-accuracy-atlas), an automated
> cross-library accuracy benchmark. The values were independently re-verified, and the repro was run
> on a clean CI runner. Nobody will be following up interactively, so everything needed to reproduce
> it is included above.*

## Filed / posted

| Date | Target | Kind | Finding | URL | Status |
|---|---|---|---|---|---|
| 2026-12-07 | mathnet/mathnet-numerics | new issue | Gamma/ChiSquared CDF = 0 at small x for small shapes (`x.AlmostEqual(0.0)` cutoff in GammaLowerRegularized) | https://github.com/mathnet/mathnet-numerics/issues/1164 | open |
| 2026-12-07 | statrs-dev/statrs | new issue | Gamma/ChiSquared `inverse_cdf` stops near 2^-30 (absolute test in `relative_eq!`); StudentsT tail linked to #435 | https://github.com/statrs-dev/statrs/issues/485 | open |
| 2026-12-07 | statrs-dev/statrs | comment on #453 | ChiSquared(300).pdf → inf, FisherSnedecor(30,3).pdf → NaN (same exponentiate-then-divide root cause) | https://github.com/statrs-dev/statrs/issues/453#issuecomment-7472548319 | posted |
| 2026-12-07 | jstat/jstat | comment on #293 | poisson.cdf(180,100) and binomial.pdf(17660,20000,0.9) → NaN (same factorial overflow) | https://github.com/jstat/jstat/issues/293#issuecomment-7472554798 | posted |
| 2026-12-07 | jstat/jstat | new issue | Inaccurate inverses: beta.inv median, chisquare/gamma.inv and normal.inv tails | https://github.com/jstat/jstat/issues/302 | open |
| 2026-12-07 | stdlib-js/stdlib | new issue | normal.quantile → −Infinity for p < ~1.1e-16 (`erfinv(2p−1)`; fix via `erfcinv(2p)`) | https://github.com/stdlib-js/stdlib/issues/17225 | open |
| 2026-12-07 | stdlib-js/stdlib | **fix PR** for #17225 | normal.quantile: use `erfcinv(2p)` for p < 0.5 (JS, factory, C) + mpmath-checked regression tests | https://github.com/stdlib-js/stdlib/pull/17226 | open |
| 2026-12-07 | statrs-dev/statrs | **fix PR** for #485 | Gamma/ChiSquared `inverse_cdf`: purely relative stop, geometric bisection, bracket-halving safeguard; midpoint overflow fixed per review; 839+195 tests pass; Atlas wrong results 141→105 | https://github.com/statrs-dev/statrs/pull/486 | open |
| 2026-12-07 | mathnet/mathnet-numerics | **fix PR** for #1164 | `GammaLowerRegularized`: exact zero checks instead of `AlmostEqual(0)`; 8 new mpmath tests; 3864 tests pass | https://github.com/mathnet/mathnet-numerics/pull/1165 | open |

## Not filed (with reason)

| Finding | Reason |
|---|---|
| Go `math.Erfcinv(1e-20)` = +Inf | Already reported: golang/go#82102 (open) |
| stdlib-js `gammainc` large-shape error | Already reported: stdlib-js/stdlib#16533, fix proposed in #16534 |
| statrs `erf`/`erfc` ~1e-10 error | Already fixed on main (statrs-dev/statrs#412), awaiting release |
| Gonum: Student t tail quantile, Poisson survival | Gonum adopted a No-AI contribution policy (gonum/gonum#2124) |
| simple-statistics: `probit(1e-30)` = −Infinity | Maintainer states autonomous AI contributions are unwelcome, and the function chain is documented as approximate |
| Julia StatsFuns.jl 2.3.1: t/F cdf and ccdf lose precision/become 0 for large \|x\| | Already reported: JuliaStats/StatsFuns.jl#239 (open) |
| GSL 2.8: gamma/chi² and beta inverse CDFs fail (NaN + error), `tdist_Pinv(p, 1)` cancellation | **Fixed in GSL 2.9** (released 2026-11-30): verified locally that all six cases return correct values. Nothing to file. |
| R 4.6.2: `qf` returns 0 / loses digits for small p | Known to R core: `src/nmath/qf.c` carries `// FIXME: (1/qb - 1) = (1 - qb)/qb; if we know qb ~= 1, should use other tail`. R's Bugzilla also requires an account. Not filed. |
| Python 3.12 `statistics.NormalDist.cdf` lower tail | Already fixed in Python 3.14. Nothing to file. |
| LibreOffice Calc 26.2.7.3: `F.INV`/`F.DIST` small-argument and `T.INV` large-df tail failures | No open duplicate found in Bugzilla (searched FINV, F.INV, TINV, T.INV, FDIST, F.DIST; the related #37218 `TINV(0.05;100000)` Err:502 was fixed long ago). Filing needs a Bugzilla account. Ready-to-file text is below. |
| Commons Math 3 (t inverse tail, `erfcInv`, normal inverse tail, gamma density) | Apache JIRA requires an account. Commons Math 3 is in maintenance mode, and its successor Commons Statistics passes every core case. Ready-to-file text is below for a human to submit if desired. |

## Ready to file (needs a human account)

### Apache Commons Math 3 (https://issues.apache.org/jira/projects/MATH)

**Title:** Tail failures in 3.6.1 distributions: TDistribution(1e5) inverse at 1e-30 returns -5.0e14; Erf.erfcInv(1e-20) returns Infinity

**Body:**

```
Commons Math 3.6.1 (latest release):

new TDistribution(1e5).inverseCumulativeProbability(1e-30)  -> -5.0000500007500125E14   (true: -11.467821021161701)
Erf.erfcInv(1e-20)                                           -> Infinity                 (true:  6.6015806223551428)
new NormalDistribution(0,1).inverseCumulativeProbability(1e-30) -> -Infinity            (true: -11.464024688443615)
new GammaDistribution(0.01, 1).density(1.8309524563808333E-16)  -> 0.0                  (true: 3.823146786583745E13)

True values: mpmath at 60 digits. Standalone repros:
https://github.com/Frostbyrne/stats-accuracy-atlas/tree/main/repros/commons-math3
Commons Statistics 1.3 returns correct values for all four.
```

### LibreOffice Calc 26.2.7.3: DROPPED 2026-12-07 (TDF Bugzilla bans AI-written reports; user chose not to file)

**Title:** FORMULA: F.INV / F.DIST lose all accuracy near 0; T.INV returns -50000 for large df in the far tail

**Body:**

```
LibreOffice 26.2.7.3 (headless, Linux x86-64):

=F.INV(1E-15;1;1)                    -> 1.11022302462516E-16   true: 2.4674011002723400E-30  (F(1,1) quantile = tan(pi*p/2)^2)
=F.DIST(2.46740110027234E-30;1;1;1)  -> 0                      true: 1.0000000000000001E-15  (F(1,1) cdf = (2/pi)*atan(sqrt(x)))
=T.INV(1E-30;100000)                 -> -50000                 true: -11.467821021161701

F.INV appears to stop at an absolute tolerance near 1.1e-16, so quantiles below that are lost.
F.DIST returns 0 for tiny x, where the true probability is small but representable. T.INV returns
exactly -50000, which looks like the bound of the search interval being returned instead of a
converged root. The related bug 37218 (TINV(0.05;100000) gave Err:502) was fixed; this is the
far-tail case. True values: mpmath at 60 digits.
Standalone repros (run on CI): https://github.com/Frostbyrne/stats-accuracy-atlas/tree/main/repros/libreoffice-calc
```

## Discoverability and citability (done)

| Date | Item | Where |
|---|---|---|
| 2026-12-07 | Public repo with description, topics, MIT license, CITATION.cff, .zenodo.json | https://github.com/Frostbyrne/stats-accuracy-atlas |
| 2026-12-07 | Live results site (re-run weekly) | https://frostbyrne.github.io/stats-accuracy-atlas/ |
| 2026-12-07 | Release v1.0.0 with the preprint PDF attached | https://github.com/Frostbyrne/stats-accuracy-atlas/releases/tag/v1.0.0 |
| 2026-12-07 | Standalone repros, re-run on CI (23/23 reproduce) | [`repros/`](repros/) |
| 2026-12-07 | Internet Archive snapshot of the results site | http://web.archive.org/web/20261207060058/https://frostbyrne.github.io/stats-accuracy-atlas/ |
| 2026-12-07 | Internet Archive snapshot of the repository | http://web.archive.org/web/20261207060117/https://github.com/Frostbyrne/stats-accuracy-atlas |

## Needs a human account (optional; not done)

| Step | Why it can't be done autonomously | How |
|---|---|---|
| Zenodo DOI | Requires logging in to Zenodo with the GitHub account | zenodo.org → log in with GitHub → enable `stats-accuracy-atlas` → re-publish release v1.0.0. `.zenodo.json` already holds the metadata, so the DOI is minted automatically. |
| Software Heritage SWHID | The anonymous save API returned HTTP 400 on 2026-12-07 | Use the form at https://archive.softwareheritage.org/save/, or wait for SWH's regular GitHub crawl |
| arXiv (cs.MS or stat.CO) | Needs an arXiv account and endorsement. arXiv does not accept AI systems as authors, so a human would have to take authorship responsibility | Submit `paper/atlas.tex` plus `paper/generated/` and `refs.bib` |
| Commons Math 3 JIRA report | Needs an Apache JIRA account | Ready-to-file text above |
