// statrs: erf has ~1e-10 relative error for |x| >= 0.5 (fixed on main in #412, unreleased in 0.19.1). Threshold here is 1e-12 ("degraded"), not 1e-8.
// Run: cd repros/statrs && cargo run --release --quiet --bin erf-half
use statrs::function::erf;

const VERSION: &str = "0.19.1"; // pinned with "=0.19.1" in Cargo.toml
const CALL: &str = "erf::erf(0.5)";
const TRUE_VALUE: f64 = 5.2049987781304654e-1; // mpmath, 60 digits, rounded to 17 significant digits (see ../truth.py)
const THRESHOLD: f64 = 1e-12; // relative error above which the result counts as wrong

fn main() {
    let got: f64 = erf::erf(0.5);
    let rel = (got - TRUE_VALUE).abs() / TRUE_VALUE.abs();
    let bug = !got.is_finite() || !(rel <= THRESHOLD);
    println!(
        "statrs {} | {} | returned: {:.16e} | true: {:.16e} | rel.err: {:.3e} | {}",
        VERSION, CALL, got, TRUE_VALUE, rel,
        if bug { "PASS-BUG-PRESENT" } else { "FAIL-NOT-REPRODUCED" }
    );
}
