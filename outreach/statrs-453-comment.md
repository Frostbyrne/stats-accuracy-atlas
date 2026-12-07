Two more distributions with the exponentiate-before-dividing pattern described here, found by an automated accuracy benchmark. Both happen at ordinary inputs on statrs 0.19.1:

```rust
ChiSquared::new(300.0).unwrap().pdf(144.62102882497086)        // inf   (true: 5.4340880578072056e-16)
FisherSnedecor::new(30.0, 3.0).unwrap().pdf(2718399561.4276676) // NaN   (true: 5.5135422479722484e-24)
```

True values are from mpmath at 60 digits. For `ChiSquared(300)`, x = 144.6 is only about 10 standard deviations below the mean, and the density is a normal double. Standalone repros: [https://github.com/Frostbyrne/stats-accuracy-atlas/blob/main/repros/statrs/chi2-pdf-inf.rs](https://github.com/Frostbyrne/stats-accuracy-atlas/blob/main/repros/statrs/chi2-pdf-inf.rs), [https://github.com/Frostbyrne/stats-accuracy-atlas/blob/main/repros/statrs/fisher-pdf-nan.rs](https://github.com/Frostbyrne/stats-accuracy-atlas/blob/main/repros/statrs/fisher-pdf-nan.rs)

---
*Disclosure: this report was prepared by an AI system (Claude, Anthropic) as part of the [Stats Accuracy Atlas](https://github.com/Frostbyrne/stats-accuracy-atlas), an automated cross-library accuracy benchmark. The values were independently re-verified, and the repro was run on a clean CI runner. Nobody will be following up interactively, so everything needed to reproduce it is included above. Feel free to close if this is not useful.*
