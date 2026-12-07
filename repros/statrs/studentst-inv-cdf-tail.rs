// statrs: Student t (nu = 0.5) quantile at p = 1e-15 returns -7.05e7 (true -1.028e29).
// Run: cd repros/statrs && cargo run --release --quiet --bin studentst-inv-cdf-tail
use statrs::distribution::{ContinuousCDF, StudentsT};

const VERSION: &str = "0.19.1"; // pinned with "=0.19.1" in Cargo.toml
const CALL: &str = "StudentsT::new(0, 1, 0.5).inverse_cdf(1e-15)";
const TRUE_VALUE: f64 = -1.0284911563163399e+29; // mpmath, 60 digits, rounded to 17 significant digits (see ../truth.py)
const THRESHOLD: f64 = 1e-8; // relative error above which the result counts as wrong

fn main() {
    let got: f64 = StudentsT::new(0.0, 1.0, 0.5).unwrap().inverse_cdf(1e-15);
    let rel = (got - TRUE_VALUE).abs() / TRUE_VALUE.abs();
    let bug = !got.is_finite() || !(rel <= THRESHOLD);
    println!(
        "statrs {} | {} | returned: {:.16e} | true: {:.16e} | rel.err: {:.3e} | {}",
        VERSION, CALL, got, TRUE_VALUE, rel,
        if bug { "PASS-BUG-PRESENT" } else { "FAIL-NOT-REPRODUCED" }
    );
}
