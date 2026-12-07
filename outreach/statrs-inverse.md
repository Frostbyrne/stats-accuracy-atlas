`Gamma::inverse_cdf` (and therefore `ChiSquared::inverse_cdf`) stops early for quantiles near 0. The result is about 1e-9 even when the true quantile is many orders of magnitude smaller:

```rust
// statrs 0.19.1
Gamma::new(1.0, 1.0).unwrap().inverse_cdf(1e-30)        // 9.313225746154785e-10 (= 2^-30); true: 1.0e-30
ChiSquared::new(1.0).unwrap().inverse_cdf(1e-15)        // 9.313225746154785e-10;           true: 1.5707963267948966e-30
```

(True values from mpmath at 60 digits. `Gamma(1,1)` is Exp(1), so its quantile is `-ln(1-p)`.) The cdf itself is accurate there: `gamma_lr(1.0, 1e-20)` returns 1e-20 correctly.

**Likely cause:** the safeguarded Newton loop ends when `prec::convergence(&mut x, next)` is true. That calls `relative_eq!`, and `approx::relative_eq` short-circuits on `|a - b| <= epsilon`, which is an **absolute** test. When the iterate bisects down from ~1 toward 0, consecutive values 2^-k and 2^-(k+1) differ by less than epsilon at k ≈ 30, so the loop stops at 2^-30. A purely relative stopping test (for example `|x - next| <= tol * |next|`), or a bracket-width-relative one, would fix it.

The `StudentsT` tail quantile has a related symptom (`StudentsT::new(0.0, 1.0, 0.5).unwrap().inverse_cdf(1e-15)` returns -7.05e7, true -1.028e29). That path goes through `inv_beta_reg`, so it may be the same issue as #435.

Standalone repros: [https://github.com/Frostbyrne/stats-accuracy-atlas/blob/main/repros/statrs/gamma-inv-cdf-tail.rs](https://github.com/Frostbyrne/stats-accuracy-atlas/blob/main/repros/statrs/gamma-inv-cdf-tail.rs), [https://github.com/Frostbyrne/stats-accuracy-atlas/blob/main/repros/statrs/studentst-inv-cdf-tail.rs](https://github.com/Frostbyrne/stats-accuracy-atlas/blob/main/repros/statrs/studentst-inv-cdf-tail.rs)

---
*Disclosure: this report was prepared by an AI system (Claude, Anthropic) as part of the [Stats Accuracy Atlas](https://github.com/Frostbyrne/stats-accuracy-atlas), an automated cross-library accuracy benchmark. The values were independently re-verified, and the repro was run on a clean CI runner. Nobody will be following up interactively, so everything needed to reproduce it is included above. Feel free to close if this is not useful.*
