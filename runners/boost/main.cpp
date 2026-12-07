// Stats Accuracy Atlas runner for Boost.Math (header-only C++).
// Usage: boost_runner <cases.tsv> <out.json>
//   cases.tsv lines: id \t dist \t fn \t x \t p1,p2,...   (see to_tsv.py)
// Uses Boost.Math's DEFAULT policy (errors throw; on x86-64 Linux double
// arguments are internally promoted to long double). Exceptions are caught
// per case and reported as "ERR:<message>".
#include <boost/version.hpp>
#include <boost/math/distributions/normal.hpp>
#include <boost/math/distributions/students_t.hpp>
#include <boost/math/distributions/chi_squared.hpp>
#include <boost/math/distributions/gamma.hpp>
#include <boost/math/distributions/fisher_f.hpp>
#include <boost/math/distributions/beta.hpp>
#include <boost/math/distributions/binomial.hpp>
#include <boost/math/distributions/poisson.hpp>
#include <boost/math/special_functions/gamma.hpp>
#include <boost/math/special_functions/erf.hpp>
#include <boost/math/special_functions/beta.hpp>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

namespace bm = boost::math;

struct Unsupported {};

template <class D>
static double dist_eval(const D& d, const std::string& fn, double x, bool discrete) {
    if (fn == "cdf") return bm::cdf(d, x);
    if (fn == "sf") return bm::cdf(bm::complement(d, x));
    if (fn == "pdf") return bm::pdf(d, x);
    if (fn == "ppf") {
        if (discrete) throw Unsupported();
        return bm::quantile(d, x);
    }
    throw Unsupported();
}

static double eval(const std::string& dist, const std::string& fn, double x, const std::vector<double>& p) {
    if (dist == "normal") return dist_eval(bm::normal_distribution<double>(p.at(0), p.at(1)), fn, x, false);
    if (dist == "t") return dist_eval(bm::students_t_distribution<double>(p.at(0)), fn, x, false);
    if (dist == "chi2") return dist_eval(bm::chi_squared_distribution<double>(p.at(0)), fn, x, false);
    // Boost gamma_distribution(shape, scale) -- same as the canonical (shape, scale).
    if (dist == "gamma") return dist_eval(bm::gamma_distribution<double>(p.at(0), p.at(1)), fn, x, false);
    if (dist == "f") return dist_eval(bm::fisher_f_distribution<double>(p.at(0), p.at(1)), fn, x, false);
    if (dist == "beta") return dist_eval(bm::beta_distribution<double>(p.at(0), p.at(1)), fn, x, false);
    // Boost binomial_distribution(n, p).
    if (dist == "binomial") return dist_eval(bm::binomial_distribution<double>(p.at(0), p.at(1)), fn, x, true);
    if (dist == "poisson") return dist_eval(bm::poisson_distribution<double>(p.at(0)), fn, x, true);
    if (dist == "special") {
        if (fn == "lgamma") return bm::lgamma(p.at(0));
        if (fn == "gamma") return bm::tgamma(p.at(0));
        if (fn == "erf") return bm::erf(p.at(0));
        if (fn == "erfc") return bm::erfc(p.at(0));
        if (fn == "erfinv") return bm::erf_inv(p.at(0));
        if (fn == "erfcinv") return bm::erfc_inv(p.at(0));
        if (fn == "gammainc_lower") return bm::gamma_p(p.at(0), p.at(1));
        if (fn == "gammainc_upper") return bm::gamma_q(p.at(0), p.at(1));
        // case args are (x, a, b); Boost is ibeta(a, b, x)
        if (fn == "betainc") return bm::ibeta(p.at(1), p.at(2), p.at(0));
        // lbeta: Boost.Math has no log-beta function; not synthesized.
        throw Unsupported();
    }
    throw Unsupported();
}

static std::string json_escape(const std::string& s) {
    std::string o;
    for (char c : s) {
        if (c == '"' || c == '\\') { o += '\\'; o += c; }
        else if ((unsigned char)c < 0x20) o += ' ';
        else o += c;
    }
    return o;
}

int main(int argc, char** argv) {
    if (argc != 3) {
        std::fprintf(stderr, "usage: %s cases.tsv out.json\n", argv[0]);
        return 2;
    }
    std::ifstream in(argv[1]);
    if (!in) { std::fprintf(stderr, "cannot open %s\n", argv[1]); return 1; }
    FILE* out = std::fopen(argv[2], "w");
    if (!out) { std::fprintf(stderr, "cannot write %s\n", argv[2]); return 1; }
    std::fputs("{", out);
    bool first = true;
    std::string line;
    long n = 0, nerr = 0;
    while (std::getline(in, line)) {
        if (line.empty()) continue;
        std::vector<std::string> f;
        std::stringstream ss(line);
        std::string tok;
        while (std::getline(ss, tok, '\t')) f.push_back(tok);
        while (f.size() < 5) f.push_back("");
        const std::string &id = f[0], &dist = f[1], &fn = f[2];
        double x = f[3].empty() ? NAN : std::strtod(f[3].c_str(), nullptr);
        std::vector<double> p;
        {
            std::stringstream ps(f[4]);
            while (std::getline(ps, tok, ',')) if (!tok.empty()) p.push_back(std::strtod(tok.c_str(), nullptr));
        }
        std::string val;
        try {
            double v = eval(dist, fn, x, p);
            char buf[64];
            if (std::isnan(v)) val = "\"NaN\"";
            else if (std::isinf(v)) val = v > 0 ? "\"Inf\"" : "\"-Inf\"";
            else { std::snprintf(buf, sizeof buf, "%.17g", v); val = buf; }
        } catch (const Unsupported&) {
            continue;
        } catch (const std::exception& e) {
            val = "\"ERR:" + json_escape(e.what()) + "\"";
            ++nerr;
        } catch (...) {
            val = "\"ERR:unknown exception\"";
            ++nerr;
        }
        std::fprintf(out, "%s\n\"%s\": %s", first ? "" : ",", id.c_str(), val.c_str());
        first = false;
        ++n;
    }
    std::fputs("\n}\n", out);
    std::fclose(out);
    std::fprintf(stderr, "boost %s: wrote %ld results (%ld errors)\n", BOOST_LIB_VERSION, n, nerr);
    return 0;
}
