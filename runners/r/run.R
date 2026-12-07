# Stats Accuracy Atlas runner for R (base 'stats' package + base special functions).
# Usage: Rscript runners/r/run.R <cases.json|cases.tsv> <out.json>
# Zero non-base dependencies: cases.json is parsed with a small regex parser that
# relies on the flat case layout {"dist":..,"params":[..],"fn":..,"x":..,"ref":..,"id":..}.

args <- commandArgs(trailingOnly = TRUE)
if (length(args) != 2) stop("usage: Rscript run.R <cases.json|cases.tsv> <out.json>")
inp <- args[1]; outp <- args[2]

read_cases_tsv <- function(path) {
  lines <- readLines(path, warn = FALSE)
  lines <- lines[nzchar(lines)]
  lapply(strsplit(lines, "\t", fixed = TRUE), function(f) {
    xs <- if (length(f) >= 4) f[4] else ""
    ps <- if (length(f) >= 5) f[5] else ""
    list(id = f[1], dist = f[2], fn = f[3],
         x = if (nzchar(xs)) as.numeric(xs) else NA_real_,
         params = if (nzchar(ps)) as.numeric(strsplit(ps, ",", fixed = TRUE)[[1]]) else numeric(0))
  })
}

read_cases_json <- function(path) {
  txt <- paste(readLines(path, warn = FALSE), collapse = "")
  objs <- regmatches(txt, gregexpr("\\{[^{}]*\\}", txt))[[1]]
  field <- function(o, key, pat) {
    m <- regmatches(o, regexec(paste0('"', key, '"\\s*:\\s*', pat), o))[[1]]
    if (length(m) < 2) NA_character_ else m[2]
  }
  num <- "(-?[0-9][0-9.eE+-]*|null|NaN|-?Infinity)"
  lapply(objs, function(o) {
    xs <- field(o, "x", num)
    ps <- field(o, "params", "\\[([^]]*)\\]")
    pv <- if (is.na(ps) || !nzchar(trimws(ps))) numeric(0) else
      as.numeric(trimws(strsplit(ps, ",", fixed = TRUE)[[1]]))
    list(id = field(o, "id", "(-?[0-9]+)"),
         dist = field(o, "dist", '"([^"]*)"'),
         fn = field(o, "fn", '"([^"]*)"'),
         x = if (is.na(xs) || xs == "null") NA_real_ else as.numeric(xs),
         params = pv)
  })
}

cases <- if (grepl("\\.tsv$", inp)) read_cases_tsv(inp) else read_cases_json(inp)

# Returns a function(x) for the case, or NULL if unsupported.
dist_fun <- function(dist, fn, p) {
  lt <- FALSE
  switch(dist,
    normal = switch(fn,
      cdf = function(x) pnorm(x, p[1], p[2]),
      sf  = function(x) pnorm(x, p[1], p[2], lower.tail = lt),
      pdf = function(x) dnorm(x, p[1], p[2]),
      ppf = function(x) qnorm(x, p[1], p[2]), NULL),
    t = switch(fn,
      cdf = function(x) pt(x, p[1]),
      sf  = function(x) pt(x, p[1], lower.tail = lt),
      pdf = function(x) dt(x, p[1]),
      ppf = function(x) qt(x, p[1]), NULL),
    chi2 = switch(fn,
      cdf = function(x) pchisq(x, p[1]),
      sf  = function(x) pchisq(x, p[1], lower.tail = lt),
      pdf = function(x) dchisq(x, p[1]),
      ppf = function(x) qchisq(x, p[1]), NULL),
    gamma = switch(fn,   # params: shape k, SCALE theta
      cdf = function(x) pgamma(x, shape = p[1], scale = p[2]),
      sf  = function(x) pgamma(x, shape = p[1], scale = p[2], lower.tail = lt),
      pdf = function(x) dgamma(x, shape = p[1], scale = p[2]),
      ppf = function(x) qgamma(x, shape = p[1], scale = p[2]), NULL),
    f = switch(fn,
      cdf = function(x) pf(x, p[1], p[2]),
      sf  = function(x) pf(x, p[1], p[2], lower.tail = lt),
      pdf = function(x) df(x, p[1], p[2]),
      ppf = function(x) qf(x, p[1], p[2]), NULL),
    beta = switch(fn,
      cdf = function(x) pbeta(x, p[1], p[2]),
      sf  = function(x) pbeta(x, p[1], p[2], lower.tail = lt),
      pdf = function(x) dbeta(x, p[1], p[2]),
      ppf = function(x) qbeta(x, p[1], p[2]), NULL),
    binomial = switch(fn,  # params: n, p; sf = P(X > x)
      cdf = function(x) pbinom(x, size = p[1], prob = p[2]),
      sf  = function(x) pbinom(x, size = p[1], prob = p[2], lower.tail = lt),
      pdf = function(x) dbinom(x, size = p[1], prob = p[2]), NULL),
    poisson = switch(fn,
      cdf = function(x) ppois(x, p[1]),
      sf  = function(x) ppois(x, p[1], lower.tail = lt),
      pdf = function(x) dpois(x, p[1]), NULL),
    special = switch(fn,
      lgamma = function(x) lgamma(p[1]),
      gamma  = function(x) gamma(p[1]),
      # regularized incomplete gamma P(a,x), Q(a,x): params (a, x)
      gammainc_lower = function(x) pgamma(p[2], shape = p[1]),
      gammainc_upper = function(x) pgamma(p[2], shape = p[1], lower.tail = FALSE),
      # regularized incomplete beta I_x(a,b): params (x, a, b)
      betainc = function(x) pbeta(p[1], p[2], p[3]),
      lbeta  = function(x) lbeta(p[1], p[2]),
      NULL),  # erf/erfc/erfinv/erfcinv: not in base R
    NULL)
}

fmt <- function(v) {
  if (length(v) != 1) return(sprintf('"ERR:result length %d"', length(v)))
  if (is.na(v)) return('"NaN"')          # covers NA and NaN
  if (is.infinite(v)) return(if (v > 0) '"Inf"' else '"-Inf"')
  sprintf("%.17g", v)
}
esc <- function(s) gsub('[\r\n\t]', ' ', gsub('"', '\\\\"', gsub('\\\\', '\\\\\\\\', s)))

out <- character(0)
for (c in cases) {
  f <- tryCatch(dist_fun(c$dist, c$fn, c$params), error = function(e) NULL)
  if (is.null(f)) next
  val <- tryCatch(
    withCallingHandlers(fmt(as.numeric(f(c$x))),
                        warning = function(w) invokeRestart("muffleWarning")),
    error = function(e) sprintf('"ERR:%s"', esc(conditionMessage(e))))
  out[length(out) + 1] <- sprintf('"%s": %s', c$id, val)
}
con <- file(outp, "w")
writeLines(c("{", paste(out, collapse = ",\n"), "}"), con)
close(con)
cat(sprintf("R %s: wrote %d results to %s\n", getRversion(), length(out), outp), file = stderr())
