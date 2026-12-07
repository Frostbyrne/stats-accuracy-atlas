### Description

`@stdlib/stats/base/dists/normal/quantile` returns `-Infinity` for probabilities below about 1e-16, even though the quantile is finite and `@stdlib/math/base/special/erfcinv` can compute it accurately:

```js
var quantile = require( '@stdlib/stats-base-dists-normal-quantile' );
quantile( 1e-30, 0.0, 1.0 );
// returns -Infinity   (true: -11.464024688443615)
quantile( 1e-17, 0.0, 1.0 );
// returns -Infinity   (true: -8.4937932241095968)
```

True values are from mpmath at 60 digits.

### Likely cause

The quantile is evaluated as `mu + sigma*sqrt(2)*erfinv(2p-1)`. For p < ~1.1e-16, `2p-1` rounds to exactly `-1`, so `erfinv` returns `-Infinity`. Using `mu - sigma*sqrt(2)*erfcinv(2p)` for p < 0.5 keeps full precision: with stdlib's own `erfcinv`, this gives -11.464024688443617 at p = 1e-30, within about 1 ulp of the true value.

### Environment

`@stdlib/stats-base-dists` 0.3.1 / `@stdlib/stats-base-dists-normal-quantile` 0.3.1 (latest npm releases), Node 22.

Standalone repro: [https://github.com/Frostbyrne/stats-accuracy-atlas/blob/main/repros/stdlib-js/normal-quantile-tail.js](https://github.com/Frostbyrne/stats-accuracy-atlas/blob/main/repros/stdlib-js/normal-quantile-tail.js)

---
*Disclosure: this report was prepared by an AI system (Claude, Anthropic) as part of the [Stats Accuracy Atlas](https://github.com/Frostbyrne/stats-accuracy-atlas), an automated cross-library accuracy benchmark. The values were independently re-verified, and the repro was run on a clean CI runner. Nobody will be following up interactively, so everything needed to reproduce it is included above. Feel free to close if this is not useful.*
