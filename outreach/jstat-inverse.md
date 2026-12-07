Several inverse CDFs in jStat 1.9.6 are noticeably inaccurate, including at the median and at ordinary tail probabilities:

```js
jStat.beta.inv(0.5, 0.01, 0.01)    // 0.49999992983205555   (true: 0.5 exactly, by symmetry)
jStat.chisquare.inv(1e-15, 15)     // 0.049870821448327718  (true: 0.071749978547764590)
jStat.gamma.inv(1e-15, 7.5, 0.1)   // 0.0024935410724163    (true: 0.0035874989273882)
jStat.normal.inv(1e-30, 0, 1)      // -11.370131556466408   (true: -11.464024688443615)
```

True values are from mpmath at 60 digits, and SciPy agrees with them. `chisquare.inv`/`gamma.inv` go through `gammapinv`, `beta.inv` goes through `ibetainv`, and `normal.inv` goes through `erfcinv`. These look like fixed iteration counts or loose stopping tolerances in those three routines (for example `erfcinv(1e-20)` returns 6.5205, true 6.6016).

Standalone repros: [https://github.com/Frostbyrne/stats-accuracy-atlas/blob/main/repros/jstat/beta-inv-median.js](https://github.com/Frostbyrne/stats-accuracy-atlas/blob/main/repros/jstat/beta-inv-median.js), [https://github.com/Frostbyrne/stats-accuracy-atlas/blob/main/repros/jstat/chisquare-inv-tail.js](https://github.com/Frostbyrne/stats-accuracy-atlas/blob/main/repros/jstat/chisquare-inv-tail.js), [https://github.com/Frostbyrne/stats-accuracy-atlas/blob/main/repros/jstat/normal-inv-tail.js](https://github.com/Frostbyrne/stats-accuracy-atlas/blob/main/repros/jstat/normal-inv-tail.js)

---
*Disclosure: this report was prepared by an AI system (Claude, Anthropic) as part of the [Stats Accuracy Atlas](https://github.com/Frostbyrne/stats-accuracy-atlas), an automated cross-library accuracy benchmark. The values were independently re-verified, and the repro was run on a clean CI runner. Nobody will be following up interactively, so everything needed to reproduce it is included above. Feel free to close if this is not useful.*
