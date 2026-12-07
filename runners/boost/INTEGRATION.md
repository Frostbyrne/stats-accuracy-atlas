# Boost.Math runner — integration notes

Library key suggestion: `boost` (name "Boost.Math", language "C++").

## Build

```sh
runners/boost/build.sh
```

(Header-only: compiles `runners/boost/main.cpp` with `g++ -O2 -std=c++17` into
`runners/boost/boost_runner`. Set `BOOST_INCLUDE=/path/to/boost_1_xx_0` to build against an
unpacked release tarball instead of the system headers; set `CXX` to change compiler.)

## Run

```sh
runners/boost/run.sh cases.json results/boost.json
```

`run.sh` also accepts `results/cases.tsv` directly (`runners/boost/run.sh results/cases.tsv results/boost.json`).
A `.json` input is converted with `to_tsv.py` using `$PY` if set, else `.venv/bin/python`, else `python3`.
Output is a JSON object `{"<id>": value}`; non-finite values are `"NaN"`, `"Inf"`, `"-Inf"`, and
exceptions are `"ERR:<what()>"`.

## Version

```sh
runners/boost/version.sh
```

Prints e.g. `1.91.0` (decoded from `BOOST_VERSION` in `boost/version.hpp`; honours `BOOST_INCLUDE`).

## CI setup

```yaml
      - name: Install Boost headers (Boost.Math)
        run: |
          sudo apt-get update
          sudo apt-get install -y --no-install-recommends libboost-dev g++
      - name: Build Boost.Math runner
        run: runners/boost/build.sh
```

Alternative that tracks the latest Boost release instead of Ubuntu's packaged one (header-only, no
build of Boost needed; replace `1.91.0` with the latest release or resolve it in a script step):

```yaml
      - name: Fetch latest Boost release headers
        run: |
          V=1.91.0; U=${V//./_}
          curl -fsSL "https://archives.boost.io/release/${V}/source/boost_${U}.tar.bz2" -o /tmp/boost.tar.bz2
          tar -xjf /tmp/boost.tar.bz2 -C "$RUNNER_TEMP" "boost_${U}/boost"
          echo "BOOST_INCLUDE=$RUNNER_TEMP/boost_${U}" >> "$GITHUB_ENV"
      - name: Build Boost.Math runner
        run: runners/boost/build.sh
```

## Repro snippet

```js
function boost(c) {
  const p = c.params, x = c.x;
  const hdr = '#include <boost/math/distributions.hpp>\n#include <boost/math/special_functions.hpp>\n#include <cstdio>\nnamespace bm = boost::math;\n';
  const wrap = expr => `${hdr}int main() { std::printf("%.17g\\n", ${expr}); }`;
  if (c.dist === 'special') {
    const m = {lgamma:'lgamma',gamma:'tgamma',erf:'erf',erfc:'erfc',erfinv:'erf_inv',erfcinv:'erfc_inv',gammainc_lower:'gamma_p',gammainc_upper:'gamma_q'}[c.fn];
    if (c.fn === 'betainc') return wrap(`bm::ibeta(${f64(p[1])}, ${f64(p[2])}, ${f64(p[0])})`);
    if (!m) return '// (not provided by Boost.Math)';
    return wrap(`bm::${m}(${p.map(f64).join(', ')})`);
  }
  const d = {normal:`bm::normal(${f64(p[0])}, ${f64(p[1])})`, t:`bm::students_t(${f64(p[0])})`, chi2:`bm::chi_squared(${f64(p[0])})`, gamma:`bm::gamma_distribution<>(${f64(p[0])}, ${f64(p[1])})`, f:`bm::fisher_f(${f64(p[0])}, ${f64(p[1])})`, beta:`bm::beta_distribution<>(${f64(p[0])}, ${f64(p[1])})`, binomial:`bm::binomial(${f64(p[0])}, ${f64(p[1])})`, poisson:`bm::poisson(${f64(p[0])})`}[c.dist];
  const call = {cdf:`bm::cdf(${d}, ${f64(x)})`, sf:`bm::cdf(bm::complement(${d}, ${f64(x)}))`, pdf:`bm::pdf(${d}, ${f64(x)})`, ppf:`bm::quantile(${d}, ${f64(x)})`}[c.fn];
  return wrap(call);
}
```

To add it to `site/index.html`, insert the body as a `boost() { ... }` method of the `S` object in
`repro()` (it uses the page's existing `f64()` helper; `f64` is required because Boost's
`cdf(dist, x)` templates do not deduce from an `int` literal `x`). Compile the snippet with
`g++ -std=c++17 snippet.cpp`.

## Notes

- Uses Boost.Math's **default policy**, as a typical user would: domain/pole/overflow/evaluation
  errors throw (caught per case and emitted as `ERR:<message>`), underflow returns 0, and on
  x86-64 Linux `double` arguments are internally promoted to `long double`
  (`promote_double<true>`). Results on platforms where `long double == double` (e.g. MSVC,
  some ARM64) may differ slightly.
- **Unsupported (skipped):** `lbeta` (Boost.Math has `beta(a,b)` but no log-beta function; we do
  not synthesize `log(beta(a,b))`), and `ppf` for `binomial`/`poisson` (per the case contract).
  Everything else is native: `cdf`, `sf` via `cdf(complement(d,x))`, `pdf`, `quantile`; `lgamma`,
  `tgamma`, `erf`, `erfc`, `erf_inv`, `erfc_inv`, `gamma_p`, `gamma_q`, `ibeta(a,b,x)` (case args
  `(x,a,b)` are reordered).
- Parameterizations: `gamma_distribution(shape, scale)` matches the canonical one directly (no rate
  conversion); `binomial_distribution(n, p)`; `students_t(nu)` is the standard t.
- Self-test (Boost 1.91.0, local): 2778 cases evaluated, **0 core-tier failures**; 5 cases over the
  1e-9 flag, all extreme tier:
  - `quantile(fisher_f(5, 10), 1e-300)` and `(…, 1e-100)` throw `evaluation_error`
    ("Root finding evaluation exceeded 200 iterations") instead of returning ~5.66e-121 / 5.66e-41.
  - `cdf(students_t(0.5), -1.028e199)` returns 0 (true 1e-100), `pdf` at the same point returns 0
    (true 4.86e-300), and `cdf(students_t(1), -3.18e299)` returns 0 (true 1e-300): underflow at huge
    |x|.
- Below the flag but visible on the site as "degraded" (~10 digits): `ibetac(0.5, 0.5, x)` for tiny
  x loses absolute accuracy (abs. error ~2.5e-12 at x=1e-17, and returns exactly 1 at
  x=2.47e-20 where the truth is 1-1e-10). This surfaces as `beta(0.5,0.5).sf(2.47e-20)`,
  `f(1,1).sf(2.47e-20)` and `f(1,1).cdf(4.05e19)` returning 1 instead of 0.9999999999. Cross-checked
  against mpmath; `scipy.special.betaincc` (which wraps Boost) shows the same values.
- Documented behaviour: Boost's discrete distributions accept real-valued `k` in `cdf`/`pdf`
  (continuous extension); the benchmark only passes integer-valued doubles, so this has no effect.
- Ubuntu's `libboost-dev` on ubuntu-latest ships an older Boost (1.83 on 24.04) than the latest
  release; use the tarball alternative in "CI setup" if the weekly run should track the latest
  release. Not tested in CI from here: only the local build with Boost 1.91.0 / GCC 16.2.1 was run.
