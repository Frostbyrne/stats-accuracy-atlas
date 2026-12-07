// statrs: chi-square(300) density at x = 144.62102882497086 returns inf (true 5.434e-16).
// Run: cd repros/statrs && cargo run --release --quiet --bin chi2-pdf-inf
use statrs::distribution::{ChiSquared, Continuous};

const VERSION: &str = "0.19.1"; // pinned with "=0.19.1" in Cargo.toml
const CALL: &str = "ChiSquared::new(300).pdf(144.62102882497086)";
const TRUE_VALUE: f64 = 5.4340880578072058e-16; // mpmath, 60 digits, rounded to 17 significant digits (see ../truth.py)
const THRESHOLD: f64 = 1e-8; // relative error above which the result counts as wrong

fn main() {
    let got: f64 = ChiSquared::new(300.0).unwrap().pdf(144.62102882497086);
    let rel = (got - TRUE_VALUE).abs() / TRUE_VALUE.abs();
    let bug = !got.is_finite() || !(rel <= THRESHOLD);
    println!(
        "statrs {} | {} | returned: {:.16e} | true: {:.16e} | rel.err: {:.3e} | {}",
        VERSION, CALL, got, TRUE_VALUE, rel,
        if bug { "PASS-BUG-PRESENT" } else { "FAIL-NOT-REPRODUCED" }
    );
}
