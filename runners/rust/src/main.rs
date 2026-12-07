// Usage: runner cases.json out.json
use serde_json::{Map, Value};
use statrs::distribution::*;
use statrs::function::{beta, erf, gamma};
use std::panic;

fn eval(c: &Value) -> Option<f64> {
    let p: Vec<f64> = c["params"].as_array()?.iter().map(|v| v.as_f64().unwrap()).collect();
    let fname = c["fn"].as_str()?;
    let dist = c["dist"].as_str()?;
    let x = c["x"].as_f64().unwrap_or(f64::NAN);

    macro_rules! cont {
        ($d:expr) => {{
            let d = $d.ok()?;
            match fname {
                "cdf" => Some(d.cdf(x)),
                "sf" => Some(d.sf(x)),
                "pdf" => Some(d.pdf(x)),
                "ppf" => Some(d.inverse_cdf(x)),
                _ => None,
            }
        }};
    }
    macro_rules! disc {
        ($d:expr) => {{
            let d = $d.ok()?;
            let k = x as u64;
            match fname {
                "cdf" => Some(d.cdf(k)),
                "sf" => Some(d.sf(k)),
                "pdf" => Some(d.pmf(k)),
                _ => None,
            }
        }};
    }
    match dist {
        "normal" => cont!(Normal::new(p[0], p[1])),
        "t" => cont!(StudentsT::new(0.0, 1.0, p[0])),
        "chi2" => cont!(ChiSquared::new(p[0])),
        "gamma" => cont!(Gamma::new(p[0], 1.0 / p[1])),
        "f" => cont!(FisherSnedecor::new(p[0], p[1])),
        "beta" => cont!(Beta::new(p[0], p[1])),
        "binomial" => disc!(Binomial::new(p[1], p[0] as u64)),
        "poisson" => disc!(Poisson::new(p[0])),
        "special" => match fname {
            "lgamma" => Some(gamma::ln_gamma(p[0])),
            "gamma" => Some(gamma::gamma(p[0])),
            "erf" => Some(erf::erf(p[0])),
            "erfc" => Some(erf::erfc(p[0])),
            "erfinv" => Some(erf::erf_inv(p[0])),
            "erfcinv" => Some(erf::erfc_inv(p[0])),
            "gammainc_lower" => Some(gamma::gamma_lr(p[0], p[1])),
            "gammainc_upper" => Some(gamma::gamma_ur(p[0], p[1])),
            "betainc" => Some(beta::beta_reg(p[1], p[2], p[0])),
            "lbeta" => Some(beta::ln_beta(p[0], p[1])),
            _ => None,
        },
        _ => None,
    }
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let cases: Vec<Value> = serde_json::from_str(&std::fs::read_to_string(&a[1]).unwrap()).unwrap();
    panic::set_hook(Box::new(|_| {}));
    let mut out = Map::new();
    for c in &cases {
        let id = c["id"].to_string();
        let r = panic::catch_unwind(|| eval(c));
        let v = match r {
            Ok(Some(f)) if f.is_finite() => Value::from(f),
            Ok(Some(f)) => Value::from(format!("{}", f)),
            Ok(None) => continue,
            Err(e) => {
                let msg = e
                    .downcast_ref::<String>()
                    .cloned()
                    .or_else(|| e.downcast_ref::<&str>().map(|s| s.to_string()))
                    .unwrap_or_default();
                Value::from(format!("ERR:panic {}", msg))
            }
        };
        out.insert(id, v);
    }
    std::fs::write(&a[2], Value::Object(out).to_string()).unwrap();
}
