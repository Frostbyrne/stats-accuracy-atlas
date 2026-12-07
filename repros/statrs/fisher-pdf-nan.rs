// statrs: F(30, 3) density at x = 2718399561.4276676 returns NaN (true 5.514e-24).
// Run: cd repros/statrs && cargo run --release --quiet --bin fisher-pdf-nan
use statrs::distribution::{Continuous, FisherSnedecor};

const VERSION: &str = "0.19.1"; // pinned with "=0.19.1" in Cargo.toml
const CALL: &str = "FisherSnedecor::new(30, 3).pdf(2718399561.4276676)";
const TRUE_VALUE: f64 = 5.5135422479722487e-24; // mpmath, 60 digits, rounded to 17 significant digits (see ../truth.py)
const THRESHOLD: f64 = 1e-8; // relative error above which the result counts as wrong

fn main() {
    let got: f64 = FisherSnedecor::new(30.0, 3.0).unwrap().pdf(2718399561.4276676);
    let rel = (got - TRUE_VALUE).abs() / TRUE_VALUE.abs();
    let bug = !got.is_finite() || !(rel <= THRESHOLD);
    println!(
        "statrs {} | {} | returned: {:.16e} | true: {:.16e} | rel.err: {:.3e} | {}",
        VERSION, CALL, got, TRUE_VALUE, rel,
        if bug { "PASS-BUG-PRESENT" } else { "FAIL-NOT-REPRODUCED" }
    );
}
