# R base stats: qf(1e-10, 1, 1) returns 0 (true 2.4674011002723397e-20).
# Cause (src/nmath/qf.c): qf = (1/qbeta(p, df2/2, df1/2, upper) - 1) * df2/df1 cancels when qbeta ~ 1;
# R's own source carries a FIXME for this.
# Run: Rscript --vanilla repros/r/qf-small-p.R
CALL <- "qf(1e-10, 1, 1)"
TRUE_VALUE = 2.4674011002723397e-20  # mpmath, 60 digits: tan(pi*p/2)^2 for F(1,1) (see ../truth.py)
THRESHOLD <- 1e-8
got <- qf(1e-10, 1, 1)
rel <- abs(got - TRUE_VALUE) / abs(TRUE_VALUE)
bug <- is.na(got) || !is.finite(got) || !(rel <= THRESHOLD)
cat(sprintf("%s %s | %s | returned: %.16e | true: %.16e | rel.err: %.3e | %s\n",
            "R stats", as.character(getRversion()), CALL, got, TRUE_VALUE, rel,
            if (bug) "PASS-BUG-PRESENT" else "FAIL-NOT-REPRODUCED"))
