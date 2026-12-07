// statrs: Gamma(shape 1, rate 1) quantile at p = 1e-30 returns 9.3e-10 (true 1e-30): bisection stops at an absolute tolerance.
// Run: cd repros/statrs && cargo run --release --quiet --bin gamma-inv-cdf-tail
use statrs::distribution::{ContinuousCDF, Gamma};

const VERSION: &str = "0.19.1"; // pinned with "=0.19.1" in Cargo.toml
const CALL: &str = "Gamma::new(1, 1).inverse_cdf(1e-30)";
const TRUE_VALUE: f64 = 1.0000000000000001e-30; // mpmath, 60 digits, rounded to 17 significant digits (see ../truth.py)
const THRESHOLD: f64 = 1e-8; // relative error above which the result counts as wrong

fn main() {
    let got: f64 = Gamma::new(1.0, 1.0).unwrap().inverse_cdf(1e-30);
    let rel = (got - TRUE_VALUE).abs() / TRUE_VALUE.abs();
    let bug = !got.is_finite() || !(rel <= THRESHOLD);
    println!(
        "statrs {} | {} | returned: {:.16e} | true: {:.16e} | rel.err: {:.3e} | {}",
        VERSION, CALL, got, TRUE_VALUE, rel,
        if bug { "PASS-BUG-PRESENT" } else { "FAIL-NOT-REPRODUCED" }
    );
}
