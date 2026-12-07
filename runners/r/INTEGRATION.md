# R (base stats) runner — integration notes

STATUS: written but NOT executed locally. Installing R without root via the suggested
micromamba route was blocked in this agent's sandbox (executing the downloaded micromamba
binary was refused by the permission layer), so there is no `selftest_results.json` /
`selftest.txt` yet. Run the self-test below once R is available before enabling it in
`run_all.sh`.

## Build

```sh
# No build step. Requires Rscript (R >= 4.0) on PATH; no CRAN packages needed.
Rscript --version
```

## Run

```sh
Rscript --vanilla runners/r/run.R cases.json results/r.json
# equivalently: runners/r/run.sh cases.json results/r.json   (also accepts results/cases.tsv)
```

Self-test:

```sh
cd runners/r && Rscript --vanilla run.R ../../cases.json selftest_results.json \
  && ../../.venv/bin/python ../../compare.py ../../cases.json r=selftest_results.json | tee selftest.txt
```

## Version

```sh
Rscript -e 'cat(as.character(getRversion()))'
```

## CI setup

```yaml
      - uses: r-lib/actions/setup-r@v2
        with:
          r-version: release
          use-public-rspm: true
      - name: R version
        run: Rscript -e 'cat(as.character(getRversion()), "\n")'
```

## Repro snippet

```js
function r(c) {
  const p = c.params, x = c.x;
  if (c.dist === 'special') {
    const m = {
      lgamma: `lgamma(${p[0]})`,
      gamma: `gamma(${p[0]})`,
      gammainc_lower: `pgamma(${p[1]}, shape = ${p[0]})`,
      gammainc_upper: `pgamma(${p[1]}, shape = ${p[0]}, lower.tail = FALSE)`,
      betainc: `pbeta(${p[0]}, ${p[1]}, ${p[2]})`,
      lbeta: `lbeta(${p[0]}, ${p[1]})`,
    }[c.fn];
    return `print(${m}, digits = 17)`;
  }
  const pre = {normal:'norm', t:'t', chi2:'chisq', gamma:'gamma', f:'f', beta:'beta', binomial:'binom', poisson:'pois'}[c.dist];
  const args = {
    normal: `${p[0]}, ${p[1]}`, t: `${p[0]}`, chi2: `${p[0]}`,
    gamma: `shape = ${p[0]}, scale = ${p[1]}`, f: `${p[0]}, ${p[1]}`, beta: `${p[0]}, ${p[1]}`,
    binomial: `size = ${p[0]}, prob = ${p[1]}`, poisson: `${p[0]}`,
  }[c.dist];
  const letter = {cdf:'p', sf:'p', pdf:'d', ppf:'q'}[c.fn];
  const tail = c.fn === 'sf' ? ', lower.tail = FALSE' : '';
  return `print(${letter}${pre}(${x}, ${args}${tail}), digits = 17)`;
}
```

## Notes

- Mapping: normal `pnorm/dnorm/qnorm(x, mu, sigma)`; t `pt/dt/qt(x, nu)`; chi2 `pchisq/...(x, k)`;
  gamma `pgamma/...(x, shape = k, scale = theta)`; F `pf/df/qf(x, d1, d2)`; beta `pbeta/...(x, a, b)`;
  binomial `pbinom/dbinom(x, size = n, prob = p)`; poisson `ppois/dpois(x, lambda)`.
  `sf` uses the native `lower.tail = FALSE` argument (for discrete distributions this is P(X > x),
  the same as SciPy's `sf`). No quantiles for binomial/poisson, as the contract says.
- Special functions: `lgamma`, `gamma`, `lbeta` are base R. The regularized incomplete gamma
  P/Q is `pgamma(x, a)` / `pgamma(x, a, lower.tail = FALSE)`, and I_x(a, b) is `pbeta(x, a, b)`.
  R documents these as the regularized incomplete gamma and beta functions (`?pgamma`, `?pbeta`).
- Not supported, so those cases are skipped: `erf`, `erfc`, `erfinv`, `erfcinv`. Base R has none of them;
  `?pnorm` only shows how to write them in terms of `pnorm`/`qnorm`, and the contract forbids synthesizing them.
- Warnings are muffled and the value R returns is kept. R warns, for example, "full precision may not have been
  achieved" from `pbeta`/`qbeta`/`qgamma`/`pt` and the non-integer-x warning from `dbinom`/`dpois`.
  NA/NaN become `"NaN"`, ±Inf become `"Inf"`/`"-Inf"`, errors become `"ERR:<message>"`.
- Documented limitations. I paraphrase these from memory of R's help pages and could not re-check them
  here because R was not installed, so verify before quoting them on the site: `?GammaDist` describes `qgamma` as
  AS 91 plus refinement steps and warns about accuracy for very small `shape`. `?TDist` says the
  non-central results are approximate, which doesn't apply here because the benchmark only uses central t. `?Beta` cites
  TOMS 708 for `pbeta`. `?Normal` cites Wichura's AS 241 for `qnorm`.
- Input-parsing caveat: R converts decimal strings with its own `R_strtod`, which is not guaranteed to be
  correctly rounded for 17-significant-digit inputs on every platform, because it accumulates in long double. On x86-64 Linux
  it is normally exact. A 1-ulp input perturbation only matters at ill-conditioned points such as far-tail quantiles,
  but keep it in mind if a lone failure looks odd.
- The JSON reader is a zero-dependency regex parser. It assumes cases.json keeps its flat object layout
  (scalar fields plus one numeric `params` array). If that changes, run it on `results/cases.tsv` instead.
