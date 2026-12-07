`Gamma.CDF` and `ChiSquared.CDF` return 0 for a whole range of small `x` when the shape is small, even though the true probability there can be large:

```csharp
// MathNet.Numerics 5.0.0
new Gamma(0.01, 1).CumulativeDistribution(1.8309524563808333e-16)        // 0   (true: 0.7)
new ChiSquared(0.1).CumulativeDistribution(1.1689264114573042e-20)       // 0   (true: 0.1)
SpecialFunctions.GammaLowerRegularized(0.01, 1.8309524563808333e-16)    // 0   (true: 0.7)
```

For shape 0.01, the 70th percentile of the distribution is at x ≈ 1.8e-16, so these are not tail values. True values are from mpmath at 60 digits, and SciPy agrees (`scipy.special.gammainc(0.01, 1.8309524563808333e-16) == 0.7000000000000001`).

**Likely cause:** `GammaLowerRegularized` starts with

```csharp
if (x.AlmostEqual(0.0)) { return 0d; }
```

`AlmostEqual` uses an absolute tolerance, so every x below about 1e-15 is treated as exactly 0. Testing `x == 0d` there (and likewise `a == 0d` in the `a.AlmostEqual(0.0)` branch above it) should fix it. The series branch handles small x correctly.

Standalone repros: [https://github.com/Frostbyrne/stats-accuracy-atlas/blob/main/repros/mathnet/gamma-cdf-zero.cs](https://github.com/Frostbyrne/stats-accuracy-atlas/blob/main/repros/mathnet/gamma-cdf-zero.cs), [https://github.com/Frostbyrne/stats-accuracy-atlas/blob/main/repros/mathnet/chisquared-cdf-zero.cs](https://github.com/Frostbyrne/stats-accuracy-atlas/blob/main/repros/mathnet/chisquared-cdf-zero.cs)

---
*Disclosure: this report was prepared by an AI system (Claude, Anthropic) as part of the [Stats Accuracy Atlas](https://github.com/Frostbyrne/stats-accuracy-atlas), an automated cross-library accuracy benchmark. The values were independently re-verified, and the repro was run on a clean CI runner. Nobody will be following up interactively, so everything needed to reproduce it is included above. Feel free to close if this is not useful.*
