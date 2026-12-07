/* Stats Accuracy Atlas runner for the GNU Scientific Library (GSL).
 *
 * Usage: gsl_runner <cases.tsv> <out.json>
 * TSV rows: id \t dist \t fn \t x \t p1,p2,...   (produced by to_tsv.py)
 * Output: {"<id>": value-or-string, ...} for every supported case.
 *
 * GSL's default error handler calls abort(); we install a handler that only
 * records the reason, and use the _e variants of special functions so that
 * every case reports either a number or "ERR:<reason>".
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <gsl/gsl_errno.h>
#include <gsl/gsl_version.h>
#include <gsl/gsl_cdf.h>
#include <gsl/gsl_randist.h>
#include <gsl/gsl_sf_gamma.h>
#include <gsl/gsl_sf_erf.h>

static char last_err[512];
static int have_err;

static void handler(const char *reason, const char *file, int line, int gsl_errno) {
    (void)file; (void)line;
    if (!have_err) { /* keep the first error of a case */
        snprintf(last_err, sizeof last_err, "%s (%s)", reason, gsl_strerror(gsl_errno));
        have_err = 1;
    }
}

enum { OK = 0, SKIP = 1, ERRV = 2 };

static void json_escape(FILE *o, const char *s) {
    for (; *s; s++) {
        unsigned char ch = (unsigned char)*s;
        if (ch == '"' || ch == '\\') { fputc('\\', o); fputc(ch, o); }
        else if (ch < 0x20) fprintf(o, "\\u%04x", ch);
        else fputc(ch, o);
    }
}

/* Convert a double holding a nonnegative integer to unsigned int. */
static int to_uint(double v, unsigned int *out) {
    if (!(v >= 0) || v > 4294967295.0 || v != floor(v)) return 0;
    *out = (unsigned int)v;
    return 1;
}

/* Special functions via the _e interface. */
static int sf_status(int status, gsl_sf_result *r, double *val) {
    if (status == GSL_SUCCESS || status == GSL_EUNDRFLW) { *val = r->val; return OK; }
    if (!have_err) {
        snprintf(last_err, sizeof last_err, "%s", gsl_strerror(status));
        have_err = 1;
    }
    return ERRV;
}

static int eval(const char *dist, const char *fn, double x, const double *p, int np, double *val) {
    gsl_sf_result r;
    if (strcmp(dist, "special") == 0) {
        if (!strcmp(fn, "lgamma") && np >= 1) return sf_status(gsl_sf_lngamma_e(p[0], &r), &r, val);
        if (!strcmp(fn, "gamma") && np >= 1) return sf_status(gsl_sf_gamma_e(p[0], &r), &r, val);
        if (!strcmp(fn, "erf") && np >= 1) return sf_status(gsl_sf_erf_e(p[0], &r), &r, val);
        if (!strcmp(fn, "erfc") && np >= 1) return sf_status(gsl_sf_erfc_e(p[0], &r), &r, val);
        if (!strcmp(fn, "gammainc_lower") && np >= 2) return sf_status(gsl_sf_gamma_inc_P_e(p[0], p[1], &r), &r, val);
        if (!strcmp(fn, "gammainc_upper") && np >= 2) return sf_status(gsl_sf_gamma_inc_Q_e(p[0], p[1], &r), &r, val);
        /* case args (x, a, b) -> gsl_sf_beta_inc(a, b, x) */
        if (!strcmp(fn, "betainc") && np >= 3) return sf_status(gsl_sf_beta_inc_e(p[1], p[2], p[0], &r), &r, val);
        if (!strcmp(fn, "lbeta") && np >= 2) return sf_status(gsl_sf_lnbeta_e(p[0], p[1], &r), &r, val);
        return SKIP; /* erfinv, erfcinv: not provided by GSL */
    }
    int cdf = !strcmp(fn, "cdf"), sf = !strcmp(fn, "sf"), pdf = !strcmp(fn, "pdf"), ppf = !strcmp(fn, "ppf");
    if (!(cdf || sf || pdf || ppf)) return SKIP;

    if (!strcmp(dist, "normal")) {
        double mu = p[0], s = p[1];
        if (cdf) *val = gsl_cdf_gaussian_P(x - mu, s);
        else if (sf) *val = gsl_cdf_gaussian_Q(x - mu, s);
        else if (pdf) *val = gsl_ran_gaussian_pdf(x - mu, s);
        else *val = mu + gsl_cdf_gaussian_Pinv(x, s);
        return OK;
    }
    if (!strcmp(dist, "t")) {
        double nu = p[0];
        if (cdf) *val = gsl_cdf_tdist_P(x, nu);
        else if (sf) *val = gsl_cdf_tdist_Q(x, nu);
        else if (pdf) *val = gsl_ran_tdist_pdf(x, nu);
        else *val = gsl_cdf_tdist_Pinv(x, nu);
        return OK;
    }
    if (!strcmp(dist, "chi2")) {
        double k = p[0];
        if (cdf) *val = gsl_cdf_chisq_P(x, k);
        else if (sf) *val = gsl_cdf_chisq_Q(x, k);
        else if (pdf) *val = gsl_ran_chisq_pdf(x, k);
        else *val = gsl_cdf_chisq_Pinv(x, k);
        return OK;
    }
    if (!strcmp(dist, "gamma")) { /* GSL uses (shape a, scale b) like the case contract */
        double a = p[0], b = p[1];
        if (cdf) *val = gsl_cdf_gamma_P(x, a, b);
        else if (sf) *val = gsl_cdf_gamma_Q(x, a, b);
        else if (pdf) *val = gsl_ran_gamma_pdf(x, a, b);
        else *val = gsl_cdf_gamma_Pinv(x, a, b);
        return OK;
    }
    if (!strcmp(dist, "f")) {
        double d1 = p[0], d2 = p[1];
        if (cdf) *val = gsl_cdf_fdist_P(x, d1, d2);
        else if (sf) *val = gsl_cdf_fdist_Q(x, d1, d2);
        else if (pdf) *val = gsl_ran_fdist_pdf(x, d1, d2);
        else *val = gsl_cdf_fdist_Pinv(x, d1, d2);
        return OK;
    }
    if (!strcmp(dist, "beta")) {
        double a = p[0], b = p[1];
        if (cdf) *val = gsl_cdf_beta_P(x, a, b);
        else if (sf) *val = gsl_cdf_beta_Q(x, a, b);
        else if (pdf) *val = gsl_ran_beta_pdf(x, a, b);
        else *val = gsl_cdf_beta_Pinv(x, a, b);
        return OK;
    }
    if (!strcmp(dist, "binomial")) {
        if (ppf) return SKIP;
        unsigned int k, n;
        if (!to_uint(x, &k) || !to_uint(p[0], &n)) {
            snprintf(last_err, sizeof last_err, "k or n not representable as unsigned int");
            have_err = 1;
            return ERRV;
        }
        double pr = p[1];
        if (cdf) *val = gsl_cdf_binomial_P(k, pr, n);
        else if (sf) *val = gsl_cdf_binomial_Q(k, pr, n);
        else *val = gsl_ran_binomial_pdf(k, pr, n);
        return OK;
    }
    if (!strcmp(dist, "poisson")) {
        if (ppf) return SKIP;
        unsigned int k;
        if (!to_uint(x, &k)) {
            snprintf(last_err, sizeof last_err, "k not representable as unsigned int");
            have_err = 1;
            return ERRV;
        }
        double mu = p[0];
        if (cdf) *val = gsl_cdf_poisson_P(k, mu);
        else if (sf) *val = gsl_cdf_poisson_Q(k, mu);
        else *val = gsl_ran_poisson_pdf(k, mu);
        return OK;
    }
    return SKIP;
}

int main(int argc, char **argv) {
    if (argc == 2 && !strcmp(argv[1], "--version")) { puts(gsl_version); return 0; }
    if (argc != 3) { fprintf(stderr, "usage: %s <cases.tsv> <out.json>\n", argv[0]); return 2; }
    FILE *in = fopen(argv[1], "r");
    if (!in) { perror(argv[1]); return 1; }
    FILE *out = fopen(argv[2], "w");
    if (!out) { perror(argv[2]); return 1; }
    gsl_set_error_handler(handler);

    char line[4096];
    int first = 1, n = 0;
    fputs("{", out);
    while (fgets(line, sizeof line, in)) {
        line[strcspn(line, "\r\n")] = 0;
        char *f[5] = {0};
        int nf = 0;
        char *s = line;
        while (nf < 5) {
            f[nf++] = s;
            char *t = strchr(s, '\t');
            if (!t) break;
            *t = 0;
            s = t + 1;
        }
        if (nf < 3) continue;
        const char *id = f[0], *dist = f[1], *fn = f[2];
        double x = (nf > 3 && f[3][0]) ? strtod(f[3], NULL) : NAN;
        double p[16];
        int np = 0;
        if (nf > 4 && f[4][0]) {
            char *q = f[4];
            while (np < 16) {
                p[np++] = strtod(q, &q);
                if (*q != ',') break;
                q++;
            }
        }
        if (strcmp(dist, "special") && np < 1) continue;

        double v = NAN;
        have_err = 0;
        last_err[0] = 0;
        int st = eval(dist, fn, x, p, np, &v);
        if (st == SKIP) continue;

        fprintf(out, "%s\n\"", first ? "" : ",");
        json_escape(out, id);
        fputs("\": ", out);
        first = 0;
        n++;
        if (st == ERRV || (isnan(v) && have_err)) {
            fputs("\"ERR:", out);
            json_escape(out, last_err);
            fputs("\"", out);
        } else if (isnan(v)) fputs("\"NaN\"", out);
        else if (isinf(v)) fputs(v > 0 ? "\"Inf\"" : "\"-Inf\"", out);
        else fprintf(out, "%.17g", v);
    }
    fputs("\n}\n", out);
    fclose(out);
    fclose(in);
    fprintf(stderr, "gsl %s: wrote %d results\n", gsl_version, n);
    return 0;
}
