# GSL (GNU Scientific Library, C) runner — integration

Library key suggestion: `gsl`, display name "GSL", language "C".

## Build

```sh
nice -n 19 taskset -c 6,7 runners/gsl/build.sh
```

(`build.sh` compiles `runners/gsl/main.c` to `runners/gsl/gsl_runner`, linking with `pkg-config --libs gsl` or `-lgsl -lgslcblas -lm`. In CI drop the `nice/taskset` prefix if you want.)

## Run

```sh
runners/gsl/run.sh results/cases.tsv results/gsl.json
# or, from JSON (converted with to_tsv.py via $PYTHON, default python3):
runners/gsl/run.sh cases.json results/gsl.json
```

## Version

```sh
runners/gsl/gsl_runner --version
```

(prints the runtime `gsl_version` string of the linked libgsl, e.g. `2.8`; alternative without building: `pkg-config --modversion gsl`)

## CI setup

```yaml
      - name: Install GSL
        run: sudo apt-get update && sudo apt-get install -y libgsl-dev pkg-config
      - name: Build GSL runner
        run: runners/gsl/build.sh
```

Note: Ubuntu 24.04 (`ubuntu-latest`) ships GSL 2.7.1, not the latest release (2.8). If the
benchmark must track the latest upstream release, use this instead of the apt step:

```yaml
      - name: Build latest GSL from source
        run: |
          curl -sSfL https://ftp.gnu.org/gnu/gsl/gsl-latest.tar.gz -o /tmp/gsl.tar.gz
          mkdir -p /tmp/gsl-src && tar -xzf /tmp/gsl.tar.gz -C /tmp/gsl-src --strip-components=1
          cd /tmp/gsl-src && ./configure --prefix="$HOME/.local" --disable-static && make -j2 && make install
          echo "PKG_CONFIG_PATH=$HOME/.local/lib/pkgconfig" >> "$GITHUB_ENV"
          echo "LD_LIBRARY_PATH=$HOME/.local/lib" >> "$GITHUB_ENV"
      - name: Build GSL runner
        run: runners/gsl/build.sh
```

## Repro snippet

```js
function gsl(c) {
  const p = c.params, x = c.x;
  const head = '#include <stdio.h>\n#include <gsl/gsl_errno.h>\n#include <gsl/gsl_cdf.h>\n#include <gsl/gsl_randist.h>\n#include <gsl/gsl_sf.h>\n';
  const wrap = call => `${head}int main(void) {\n  gsl_set_error_handler_off();\n  printf("%.17g\\n", ${call});\n  return 0;\n}\n// cc repro.c -lgsl -lgslcblas -lm`;
  if (c.dist === 'special') {
    const m = {lgamma:'gsl_sf_lngamma', gamma:'gsl_sf_gamma', erf:'gsl_sf_erf', erfc:'gsl_sf_erfc', gammainc_lower:'gsl_sf_gamma_inc_P', gammainc_upper:'gsl_sf_gamma_inc_Q', lbeta:'gsl_sf_lnbeta'}[c.fn];
    if (c.fn === 'betainc') return wrap(`gsl_sf_beta_inc(${p[1]}, ${p[2]}, ${p[0]})`);
    if (!m) return `// GSL has no ${c.fn}`;
    return wrap(`${m}(${p.join(', ')})`);
  }
  const suf = {cdf:'P', sf:'Q', ppf:'Pinv'}[c.fn];
  if (c.dist === 'normal') {
    const arg = p[0] === 0 ? `${x}` : `${x} - ${p[0]}`;
    if (c.fn === 'pdf') return wrap(`gsl_ran_gaussian_pdf(${arg}, ${p[1]})`);
    if (c.fn === 'ppf') return wrap(p[0] === 0 ? `gsl_cdf_gaussian_Pinv(${x}, ${p[1]})` : `${p[0]} + gsl_cdf_gaussian_Pinv(${x}, ${p[1]})`);
    return wrap(`gsl_cdf_gaussian_${suf}(${arg}, ${p[1]})`);
  }
  if (c.dist === 'binomial') {
    if (c.fn === 'pdf') return wrap(`gsl_ran_binomial_pdf(${x}, ${p[1]}, ${p[0]})`);
    return wrap(`gsl_cdf_binomial_${suf}(${x}, ${p[1]}, ${p[0]})`);
  }
  if (c.dist === 'poisson') {
    if (c.fn === 'pdf') return wrap(`gsl_ran_poisson_pdf(${x}, ${p[0]})`);
    return wrap(`gsl_cdf_poisson_${suf}(${x}, ${p[0]})`);
  }
  const n = {t:'tdist', chi2:'chisq', gamma:'gamma', f:'fdist', beta:'beta'}[c.dist];
  if (c.fn === 'pdf') return wrap(`gsl_ran_${n}_pdf(${[x, ...p].join(', ')})`);
  return wrap(`gsl_cdf_${n}_${suf}(${[x, ...p].join(', ')})`);
}
```

Inside `repro()`'s `S` object this becomes `gsl() { ... }` with the first line (`const p = ..., x = ...`)
dropped, since `repro()` already defines `p` and `x`. GSL's gamma functions take (shape a, scale b),
the same as the case contract, so no conversion is needed. Binomial is `(k, p, n)` with unsigned `k`, `n`.

## Notes

- Version tested locally: GSL 2.8 (Arch/CachyOS package `gsl 2.8-1`). 2766 of 2784 cases evaluated.
- **Unsupported (skipped):** `erfinv`, `erfcinv` (GSL has no inverse error function), and `ppf` for
  binomial/poisson (the contract excludes them, and GSL has no discrete quantile functions anyway). `sf` is scored for all distributions: GSL has native upper-tail `_Q`
  functions for each one.
- **Error handling:** GSL's default handler calls `abort()`. The runner installs a handler that records
  the reason. A result is reported as `ERR:<reason>` when a `gsl_sf_*_e` call returns an error status
  (other than `GSL_EUNDRFLW`, where the value, usually 0, is kept), or when a `gsl_cdf_*` call returns NaN
  after raising an error. NaN without an error raised is reported as `"NaN"`.
- **Normal with mu != 0:** GSL's Gaussian functions take no mean, so the runner computes `x - mu` (and
  `mu + Pinv`) in double precision. This is the standard way to use the API. No case failed because of it.
- **Failures are all quantiles (`*_Pinv`), plus the t(0.5) far tail.** Core-tier failures (32 cases):
  - `gsl_cdf_fdist_Pinv` rejects `nu1 < 1` with `GSL_EDOM` ("nu1 < 1"). It fails for every p with
    F(0.5, 0.7), even the median. `gsl_cdf_fdist_P/Q` accept `nu1 < 1`. The reference manual does not
    document this restriction.
  - `gsl_cdf_gamma_Pinv`, `gsl_cdf_chisq_Pinv`, `gsl_cdf_beta_Pinv` raise "inverse failed to converge"
    (`GSL_EFAILED`) and return NaN when the quantile is tiny (gamma shape 0.01, chi2 k = 0.1, beta(0.01, 0.01),
    including the 0.3/0.7 quantiles that underflow toward 0 or round to 1), for p = 1e-30 or 1e-10 with large
    shape (gamma 1000 and 10000, chi2 10000), and for beta(2000, 2000) at p = 1e-6. Checked with a standalone
    program using `gsl_set_error_handler_off()`. The NaN comes from GSL itself, not from this runner.
  - `gsl_cdf_tdist_Pinv(P, 1)` (Cauchy case) loses relative accuracy in the lower tail: 5e-7 relative error
    at p = 1e-10, 9e-3 at 1e-15, and wrong by 1e13x at 1e-30. This is consistent with a closed form that
    evaluates `tan(pi*(P - 0.5))`, so P - 0.5 cancels.
  - None of these are documented in the GSL reference manual (it gives no accuracy statements for the
    `gsl_cdf_*` inverses).
- Extreme-tier failures (71 more): the same Pinv convergence NaNs at p = 1e-100 and 1e-300; `-Inf` from
  `gsl_cdf_tdist_Pinv(1e-300, 2.5)`; `gsl_cdf_tdist_P`/`gsl_ran_tdist_pdf` return 0 for nu = 0.5 at
  x ~ -1e199 (true values 1e-100 and 4.9e-300).
- No CDF, survival, density or special-function case scored above 1e-9 relative error.
- CI caveat: apt's `libgsl-dev` on `ubuntu-latest` is 2.7.1. The local self-test used 2.8. Results may differ
  slightly between them. A source-build step is given above if you want the latest release.
