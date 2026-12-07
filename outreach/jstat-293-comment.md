The same overflow happens with much smaller parameters, and it also affects `binomial.pdf`, on jStat 1.9.6:

```js
jStat.poisson.cdf(180, 100)            // NaN   (true: 0.99999999999977474)
jStat.binomial.pdf(17660, 20000, 0.9)  // NaN   (true: 4.4165292578994875e-16)
```

True values are from mpmath at 60 digits. Computing the pmf in log space (`k*log(lambda) - lambda - gammaln(k+1)`, and the analogous `gammaln`-based binomial coefficient) avoids the factorial overflow. Standalone repros: [https://github.com/Frostbyrne/stats-accuracy-atlas/blob/main/repros/jstat/poisson-cdf-nan.js](https://github.com/Frostbyrne/stats-accuracy-atlas/blob/main/repros/jstat/poisson-cdf-nan.js), [https://github.com/Frostbyrne/stats-accuracy-atlas/blob/main/repros/jstat/binomial-pdf-nan.js](https://github.com/Frostbyrne/stats-accuracy-atlas/blob/main/repros/jstat/binomial-pdf-nan.js)

---
*Disclosure: this report was prepared by an AI system (Claude, Anthropic) as part of the [Stats Accuracy Atlas](https://github.com/Frostbyrne/stats-accuracy-atlas), an automated cross-library accuracy benchmark. The values were independently re-verified, and the repro was run on a clean CI runner. Nobody will be following up interactively, so everything needed to reproduce it is included above. Feel free to close if this is not useful.*
