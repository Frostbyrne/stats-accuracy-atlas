# Independent verification

Before publication, the worst failing core-tier case for every (library, function) pair (76 claims) was
re-checked by a separate agent that had **no access to this harness's reference code** (`ref.py`,
`gen_cases.py`, `analyze.py`). For each claim it:

1. computed the true value with its own mpmath formulas at 80 digits and cross-checked against SciPy;
2. reproduced the library output with a freshly written minimal program in that library's language,
   re-deriving each constructor's parameterization (rate vs scale, argument order);
3. checked the library's own documentation and source for documented limitations.

**Result:** 65 confirmed, 10 documented limitations, 1 misattributed, 0 wrong references.

Actions taken on its findings:

- **Misattribution fixed:** the Go runner had called the Go *standard library* `math.Erfcinv` (and `Erf`, `Lgamma`, …)
  while labelling the results "Gonum". Those functions are now scored as a separate library, "Go math (stdlib)".
- **Documented limitations** are labelled † on the site, quoting the library's own words. They are still scored
  as wrong, because users get wrong numbers, but nobody should read them as hidden bugs.
- Several confirmed items share one root cause (the stdlib-js incomplete gamma for large shapes, upstream #16533).
  The site notes this.

## All claims

| # | Library | Function | Params | x | True | Library returned | Rel. error | Verdict |
|---|---|---|---|---|---|---|---|---|
| 0 | stdlib-js | normal.ppf | `[0, 1]` | 1e-30 | -11.46402469 | -Infinity | inf | CONFIRMED |
| 1 | stdlib-js | f.cdf | `[1, 1]` | 2.46740110027234e-30 | 1e-15 | 0 | 1 | CONFIRMED |
| 2 | stdlib-js | chi2.cdf | `[10000.0]` | 9925.358009834968 | 0.3 | 0.28979404960557575 | 0.034 | CONFIRMED |
| 3 | stdlib-js | gamma.cdf | `[1000, 1]` | 1016.3382513786677 | 0.7 | 0.6939460505864303 | 0.0086 | CONFIRMED |
| 4 | stdlib-js | special.gammainc_upper | `[1000.0, 1100.0]` | None | 0.001059323254 | 0.001068391425578688 | 0.0086 | CONFIRMED |
| 5 | stdlib-js | special.gammainc_lower | `[10000.0, 10000.0]` | None | 0.5013298083 | 0.4973404187809929 | 0.008 | CONFIRMED |
| 6 | stdlib-js | poisson.cdf | `[100000.0]` | 100000 | 0.5008410431 | 0.5021076167194722 | 0.0025 | CONFIRMED |
| 7 | stdlib-js | gamma.ppf | `[1000, 1]` | 0.7 | 1016.338251 | 1016.8824828067083 | 0.00054 | CONFIRMED |
| 8 | stdlib-js | chi2.ppf | `[10000.0]` | 0.3 | 9925.35801 | 9929.345231566032 | 0.0004 | CONFIRMED |
| 9 | jStat | binomial.pdf | `[20000, 0.9]` | 17660 | 4.416529258e-16 | NaN | inf | CONFIRMED |
| 10 | jStat | poisson.cdf | `[100]` | 180 | 1 | NaN | inf | CONFIRMED |
| 11 | jStat | poisson.pdf | `[100]` | 180 | 1.851741607e-13 | NaN | inf | CONFIRMED |
| 12 | jStat | normal.cdf | `[0, 1]` | -11.464024688443615 | 1e-30 | 0 | 1 | CONFIRMED |
| 13 | jStat | t.cdf | `[0.5]` | -1.0284911563163399e+29 | 1e-15 | 0 | 1 | CONFIRMED |
| 14 | jStat | binomial.cdf | `[1000, 0.5]` | 373 | 4.362825634e-16 | 0 | 1 | CONFIRMED |
| 15 | jStat | f.ppf | `[30, 3]` | 1e-30 | 0.0009134064118 | 0.0001433893946186424 | 0.84 | CONFIRMED |
| 16 | jStat | chi2.ppf | `[15]` | 1e-15 | 0.07174997855 | 0.04987082144832772 | 0.3 | CONFIRMED |
| 17 | jStat | gamma.ppf | `[7.5, 0.1]` | 1e-15 | 0.003587498927 | 0.002493541072416386 | 0.3 | CONFIRMED |
| 18 | jStat | special.erfcinv | `[1e-20]` | None | 6.601580622 | 6.52054488614275 | 0.012 | CONFIRMED |
| 19 | jStat | normal.ppf | `[0, 1]` | 1e-30 | -11.46402469 | -11.370131556466408 | 0.0082 | CONFIRMED |
| 20 | jStat | special.erfc | `[5]` | None | 1.537459794e-12 | 1.5374368445009168e-12 | 1.5e-05 | CONFIRMED |
| 21 | jStat | f.cdf | `[0.5, 0.7]` | 2.1276209499711308e+16 | 0.999999 | 1 | 1e-06 | CONFIRMED |
| 22 | jStat | special.erf | `[1e-10]` | None | 1.128379167e-10 | 1.1283796119698764e-10 | 3.9e-07 | CONFIRMED |
| 23 | jStat | beta.cdf | `[50, 0.2]` | 0.9699947044479307 | 0.025 | 0.024999995783121856 | 1.7e-07 | CONFIRMED |
| 24 | jStat | beta.ppf | `[0.01, 0.01]` | 0.5 | 0.5 | 0.49999992983205555 | 1.4e-07 | CONFIRMED |
| 25 | jStat | special.betainc | `[0.375, 3000, 5000]` | None | 0.5007677793 | 0.5007677225575783 | 1.1e-07 | CONFIRMED |
| 26 | jStat | t.ppf | `[0.5]` | 0.3 | -1.009525879 | -1.0095258335368058 | 4.5e-08 | CONFIRMED |
| 27 | jStat | t.pdf | `[2.5]` | -1.7302509288071766 | 0.09122228772 | 0.09122229138337065 | 4e-08 | CONFIRMED |
| 28 | jStat | special.lbeta | `[0.001, 100000000.0]` | None | 6.888758205 | 6.888757944107056 | 3.8e-08 | CONFIRMED |
| 29 | jStat | f.pdf | `[30, 3]` | 2718399561.4276676 | 5.513542248e-24 | 5.5135424503558596e-24 | 3.7e-08 | CONFIRMED |
| 30 | simple-statistics | normal.ppf | `[0, 1]` | 1e-30 | -11.46402469 | -Infinity | inf | CONFIRMED |
| 31 | simple-statistics | normal.cdf | `[0, 1]` | -11.464024688443615 | 1e-30 | 0.001 | 1e+27 | DOCUMENTED-LIMITATION |
| 32 | simple-statistics | special.erfinv | `[1e-10]` | None | 8.862269255e-11 | 2.6675262432247663e-8 | 3e+02 | DOCUMENTED-LIMITATION |
| 33 | simple-statistics | special.erf | `[1e-10]` | None | 1.128379167e-10 | -2.988716185647888e-8 | 2.7e+02 | DOCUMENTED-LIMITATION |
| 34 | statrs | chi2.pdf | `[300]` | 144.62102882497086 | 5.434088058e-16 | inf | inf | CONFIRMED |
| 35 | statrs | f.pdf | `[30, 3]` | 2718399561.4276676 | 5.513542248e-24 | NaN | inf | CONFIRMED |
| 36 | statrs | gamma.ppf | `[1, 1]` | 1e-30 | 1e-30 | 9.313225746154785e-10 | 9.3e+20 | CONFIRMED |
| 37 | statrs | chi2.ppf | `[1]` | 1e-15 | 1.570796327e-30 | 9.313225746154785e-10 | 5.9e+20 | CONFIRMED |
| 38 | statrs | f.ppf | `[2, 50]` | 1e-30 | 1e-30 | 1.34065710643151e-14 | 1.3e+16 | CONFIRMED |
| 39 | statrs | beta.ppf | `[0.5, 0.5]` | 1e-15 | 2.4674011e-30 | 1.1803538863838307e-16 | 4.8e+13 | CONFIRMED |
| 40 | statrs | t.ppf | `[0.5]` | 1e-15 | -1.028491156e+29 | -7.052989493368979e7 | 1 | CONFIRMED |
| 41 | statrs | f.sf | `[1, 1]` | 4.052846675025408e+19 | 1.000000083e-10 | 0e0 | 1 | CONFIRMED |
| 42 | statrs | f.cdf | `[0.5, 0.7]` | 2.1276209499711308e+16 | 0.999999 | 1e0 | 1e-06 | CONFIRMED |
| 43 | statrs | special.lbeta | `[0.001, 100000000.0]` | None | 6.888758205 | 6.888757944107056e0 | 3.8e-08 | CONFIRMED |
| 44 | Gonum | special.erfcinv | `[1e-20]` | None | 6.601580622 | +Inf | inf | NOT-REPRODUCED |
| 45 | Gonum | t.ppf | `[100000.0]` | 1e-30 | -11.46782102 | -3.001199635935769e+10 | 2.6e+09 | CONFIRMED |
| 46 | Gonum | chi2.ppf | `[0.1]` | 0.1 | 1.168926411e-20 | 2.0456370313836048e-16 | 1.7e+04 | CONFIRMED |
| 47 | Gonum | gamma.ppf | `[0.5, 2]` | 1e-15 | 1.570796327e-30 | 0 | 1 | CONFIRMED |
| 48 | Gonum | f.sf | `[1, 1]` | 4.052846675025408e+19 | 1.000000083e-10 | 0 | 1 | CONFIRMED |
| 49 | Gonum | poisson.sf | `[0.01]` | 6 | 1.966842803e-18 | 0 | 1 | CONFIRMED |
| 50 | Gonum | beta.sf | `[0.01, 0.01]` | 6.428119935718613e-23 | 0.7 | 1 | 0.43 | CONFIRMED |
| 51 | Gonum | binomial.sf | `[20000, 0.9]` | 18339 | 1.048405514e-16 | 1.1102230246251565e-16 | 0.059 | CONFIRMED |
| 52 | Gonum | f.cdf | `[0.5, 0.7]` | 2.1276209499711308e+16 | 0.999999 | 1 | 1e-06 | CONFIRMED |
| 53 | Gonum | special.lbeta | `[0.001, 100000000.0]` | None | 6.888758205 | 6.888758420944214 | 3.1e-08 | CONFIRMED |
| 54 | Commons Math 3 | normal.ppf | `[0, 1]` | 1e-30 | -11.46402469 | -Infinity | inf | CONFIRMED |
| 55 | Commons Math 3 | special.erfcinv | `[1e-20]` | None | 6.601580622 | Infinity | inf | CONFIRMED |
| 56 | Commons Math 3 | t.ppf | `[100000.0]` | 1e-30 | -11.46782102 | -5.0000500007500125E14 | 4.4e+13 | CONFIRMED |
| 57 | Commons Math 3 | beta.ppf | `[0.01, 0.01]` | 0.3 | 6.428119936e-23 | 1.1175870895385756E-9 | 1.7e+13 | DOCUMENTED-LIMITATION |
| 58 | Commons Math 3 | gamma.ppf | `[0.01, 1]` | 0.7 | 1.830952456e-16 | 1.7322583311843142E-9 | 9.5e+06 | DOCUMENTED-LIMITATION |
| 59 | Commons Math 3 | chi2.ppf | `[0.1]` | 0.3 | 4.075794377e-11 | 1.6081158072584933E-9 | 38 | DOCUMENTED-LIMITATION |
| 60 | Commons Math 3 | chi2.pdf | `[0.1]` | 1.1689264114573042e-20 | 4.27742923e+17 | 0.0 | 1 | CONFIRMED |
| 61 | Commons Math 3 | gamma.pdf | `[0.01, 1]` | 1.8309524563808333e-16 | 3.823146787e+13 | 0.0 | 1 | CONFIRMED |
| 62 | Commons Math 3 | f.ppf | `[1, 1]` | 1e-15 | 2.4674011e-30 | 0.0 | 1 | DOCUMENTED-LIMITATION |
| 63 | Commons Math 3 | binomial.cdf | `[1000, 0.5]` | 373 | 4.362825634e-16 | 4.440892098500626E-16 | 0.018 | CONFIRMED |
| 64 | Commons Math 3 | f.cdf | `[0.5, 0.7]` | 2.1276209499711308e+16 | 0.999999 | 1.0 | 1e-06 | CONFIRMED |
| 65 | Math.NET Numerics | t.ppf | `[0.5]` | 1e-15 | -1.028491156e+29 | ERR:NonConvergenceException The algorith | inf | DOCUMENTED-LIMITATION |
| 66 | Math.NET Numerics | f.ppf | `[1, 1]` | 0.999 | 405284.0679 | ERR:NonConvergenceException The algorith | inf | DOCUMENTED-LIMITATION |
| 67 | Math.NET Numerics | f.pdf | `[30, 3]` | 2718399561.4276676 | 5.513542248e-24 | NaN | inf | CONFIRMED |
| 68 | Math.NET Numerics | beta.ppf | `[0.01, 0.01]` | 0.3 | 6.428119936e-23 | 6.603519551225365E-13 | 1e+10 | DOCUMENTED-LIMITATION |
| 69 | Math.NET Numerics | chi2.ppf | `[0.1]` | 0.1 | 1.168926411e-20 | 2.2204460492503147E-15 | 1.9e+05 | CONFIRMED |
| 70 | Math.NET Numerics | gamma.ppf | `[0.5, 2]` | 1e-10 | 1.570796327e-20 | 2.220446049250311E-15 | 1.4e+05 | CONFIRMED |
| 71 | Math.NET Numerics | chi2.cdf | `[0.1]` | 1.1689264114573042e-20 | 0.1 | 0 | 1 | CONFIRMED |
| 72 | Math.NET Numerics | gamma.cdf | `[0.01, 1]` | 1.8309524563808333e-16 | 0.7 | 0 | 1 | CONFIRMED |
| 73 | Math.NET Numerics | poisson.cdf | `[100]` | 20 | 1.905558742e-22 | 0 | 1 | CONFIRMED |
| 74 | Math.NET Numerics | f.cdf | `[0.5, 0.7]` | 2.1276209499711308e+16 | 0.999999 | 1 | 1e-06 | CONFIRMED |
| 75 | Math.NET Numerics | special.lbeta | `[0.001, 100000000.0]` | None | 6.888758205 | 6.888757944107056 | 3.8e-08 | CONFIRMED |

Raw record: [`verification.json`](verification.json).

## Round 2: libraries added later (R, Julia, Boost.Math, GSL)

Same protocol: for each new library, a separate agent that had not seen that library's runner
re-derived the worst failing core-tier cases from scratch (its own mpmath truth, its own minimal program,
and a check of the library's docs). Boost.Math had no core-tier failures to verify. R's runner could only
be executed on CI (a local install was blocked by a permission check), so R is reported from CI results.

### gsl: 1 documented-limitation, 11 confirmed

| Call | Library returned | True | Verdict | Note |
|---|---|---|---|---|
| `gsl_cdf_fdist_Pinv(0.5, 0.5, 0.7)` | NaN + GSL_EDOM 'nu1 < 1' (fdistinv.c:44) | 0.60376009505244533001 | DOCUMENTED-LIMITATION | The F distribution is mathematically valid for nu1=0.5, but cdf/fdistinv.c has a deliberate explicit check `if (nu1 < 1.0) CDF_ERROR("nu1 < 1", GSL_EDOM)` (same for nu2). The restriction is in the source, not in the manu |
| `gsl_cdf_beta_Pinv(1e-06, 2000, 2000)` | NaN + GSL_EFAILED (betainv.c:181) | 0.46247154997416352388 | CONFIRMED | GSL_EFAILED 'inverse failed to converge' raised and NaN returned; the manual (doc/randist.rst) lists no parameter/tail restriction for this function, so the input is documented-valid. GSL fails loudly rather than returni |
| `gsl_cdf_beta_Pinv(0.7, 0.01, 0.01)` | NaN + GSL_EFAILED (betainv.c:181) | 1 - 6.4281199357186124 | CONFIRMED | GSL_EFAILED 'inverse failed to converge' raised and NaN returned; the manual (doc/randist.rst) lists no parameter/tail restriction for this function, so the input is documented-valid. GSL fails loudly rather than returni |
| `gsl_cdf_gamma_Pinv(1e-10, 10000, 3)` | NaN + GSL_EFAILED (gammainv.c:111) | 28130.885046133162556 | CONFIRMED | GSL_EFAILED 'inverse failed to converge' raised and NaN returned; the manual (doc/randist.rst) lists no parameter/tail restriction for this function, so the input is documented-valid. GSL fails loudly rather than returni |
| `gsl_cdf_gamma_Pinv(1e-30, 1000, 1)` | NaN + GSL_EFAILED (gammainv.c:111) | 679.63065462643155002 | CONFIRMED | GSL_EFAILED 'inverse failed to converge' raised and NaN returned; the manual (doc/randist.rst) lists no parameter/tail restriction for this function, so the input is documented-valid. GSL fails loudly rather than returni |
| `gsl_cdf_gamma_Pinv(0.7, 0.01, 1)` | NaN + GSL_EFAILED (gammainv.c:111) | 1.8309524563808334366e | CONFIRMED | GSL_EFAILED 'inverse failed to converge' raised and NaN returned; the manual (doc/randist.rst) lists no parameter/tail restriction for this function, so the input is documented-valid. GSL fails loudly rather than returni |
| `gsl_cdf_chisq_Pinv(1e-30, 10000)` | NaN + GSL_EFAILED (gammainv.c:111 via ch | 8464.5442978975565186 | CONFIRMED | GSL_EFAILED 'inverse failed to converge' raised and NaN returned; the manual (doc/randist.rst) lists no parameter/tail restriction for this function, so the input is documented-valid. GSL fails loudly rather than returni |
| `gsl_cdf_chisq_Pinv(0.1, 0.1)` | NaN + GSL_EFAILED (gammainv.c:111) | 1.1689264114573042248e | CONFIRMED | GSL_EFAILED 'inverse failed to converge' raised and NaN returned; the manual (doc/randist.rst) lists no parameter/tail restriction for this function, so the input is documented-valid. GSL fails loudly rather than returni |
| `gsl_cdf_chisq_Pinv(0.3, 0.1)` | NaN + GSL_EFAILED (gammainv.c:111) | 4.0757943774653287727e | CONFIRMED | GSL_EFAILED 'inverse failed to converge' raised and NaN returned; the manual (doc/randist.rst) lists no parameter/tail restriction for this function, so the input is documented-valid. GSL fails loudly rather than returni |
| `gsl_cdf_tdist_Pinv(1e-30, 1)` | -16331239353195370 (rel err 0.99995) | -3.1830988618379064501 | CONFIRMED | Root cause in tdistinv.c: for nu==1 GSL returns tan(M_PI*(P-0.5)) directly. In double, P-0.5 == -0.5 exactly for P=1e-30, so it evaluates tan(-M_PI/2 rounded) = -1.633e16. This is catastrophic cancellation. GSL's own gsl |
| `gsl_cdf_tdist_Pinv(1e-15, 1)` | -315471663322406.12 (rel err 8.9e-3) | -318309886183790.64680 | CONFIRMED | Same cancellation in tan(M_PI*(P-0.5)) for nu==1. Silent wrong value. gsl_cdf_cauchy_Pinv gets this right. [GSL 2.8 (system libgsl, pkg-config 2.8); own program /tmp/atlas-verify-gsl/v.c; truth: mpmath 65 digits, log-spa |
| `gsl_cdf_tdist_Pinv(1e-10, 1)` | -3183097229.9361382 (rel err 5.1e-7) | -3183098861.8379065993 | CONFIRMED | Same cancellation for nu==1. gsl_cdf_tdist_P(got,1)=1.0000005e-10, which confirms the inverse is off by about 5e-7 relative. Silent wrong value. [GSL 2.8 (system libgsl, pkg-config 2.8); own program /tmp/atlas-verify-gsl |

Raw record: [`runners/gsl/verification.json`](runners/gsl/verification.json).

### julia: 12 confirmed

| Call | Library returned | True | Verdict | Note |
|---|---|---|---|---|
| `cdf(TDist(1.0), -3183098861.837907)` | 0.0 | 9.9999999999999996161e | CONFIRMED | Truth = atan(1/\|x\|)/pi (Cauchy closed form) = I_z(1/2,1/2)/2, agree. cdf(Cauchy(),x) in the same library gives 9.99999528e-11 and beta_inc(0.5,0.5,1/(1+x^2))[1]/2 gives 1e-10, so the zero is avoidable. x^2/(1+x^2) roun |
| `ccdf(TDist(0.5), 102849115625.71901)` | 0.0 | 1.0000000000287556765e | CONFIRMED | Total loss: r = x^2/0.5 ~ 2e22, u rounds to 1. beta_inc(0.25,0.5,0.5/(0.5+x^2))[1]/2 = 1.0000000000287559e-6 in-library. |
| `ccdf(FDist(1.0, 1.0), 4.052846675025408e19)` | 0.0 | 1.0000000827403710144e | CONFIRMED | Truth also = 1-2/pi*atan(sqrt(x)) closed form for F(1,1). beta_inc(0.5,0.5,1/(1+x))[1] = 1.000000082740371e-10 in-library. exp(logccdf(...)) also 0. |
| `ccdf(FDist(0.5, 0.7), 2.1276209499711308e16)` | 0.0 | 1.0000000000287556674e | CONFIRMED | r = 0.5x/0.7 ~ 1.5e16 > 2^53, u rounds to 1.0, beta_inc upper = 0. |
| `cdf(TDist(2.5), -876543788227.9991)` | 0.0 | 1.000000000000000141e- | CONFIRMED | r = x^2/2.5 ~ 3e23; total loss. |
| `cdf(TDist(0.5), -102849115631.63402)` | 0.0 | 9.9999999999999991852e | CONFIRMED | Same mechanism as 274. |
| `ccdf(TDist(1.0), 31856450773459.215)` | 0.0 | 9.9920072216264088179e | CONFIRMED | Cauchy closed form agrees with I_z route. Total loss. |
| `cdf(TDist(2.5), -876543.78822689)` | 1.0000104675722914e-15 | 1.0000000000000000351e | CONFIRMED | rel err 1.05e-5 (r ~ 3e11, ~r*eps). Partial cancellation, same root cause. |
| `ccdf(FDist(1.0, 1.0), 405284734545.376)` | 9.999916003690194e-7 | 1.0000000000287556384e | CONFIRMED | rel err 8.4e-6; matches F(1,1) closed form truth. Partial cancellation. |
| `cdf(TDist(1.0), -318309.8861827435)` | 1.0000028493125668e-6 | 1.0000000000000000002e | CONFIRMED | rel err 2.85e-6; Cauchy closed form truth. Partial cancellation (r ~ 1e11). |
| `cdf(FDist(0.5, 0.7), 2.1276209499711308e16)` | 1.0 | 0.99999899999999997124 | CONFIRMED | rel err 1.0e-6: u rounds to 1.0 so beta_inc lower returns exactly 1. Same root cause as 1899; the cdf here is representable (0.999999) so returning 1.0 exceeds the 1e-8 threshold. |
| `ccdf(FDist(30.0, 3.0), 2.7183995614276676e9)` | 9.992007588399395e-15 | 9.992007221626410164e- | CONFIRMED | rel err 3.67e-8 (r = 10*x ~ 2.7e10, r*eps ~ 3e-6 bound; observed smaller). Exceeds 1e-8, marginal but same root cause. |

Raw record: [`runners/julia/verification.json`](runners/julia/verification.json).

