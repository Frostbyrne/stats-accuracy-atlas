# Usage: julia --project=runners/julia runners/julia/run.jl <cases.json|cases.tsv> <out.json>
# Stats Accuracy Atlas runner for Distributions.jl + SpecialFunctions.jl.
using Distributions, SpecialFunctions
import JSON

struct Case
    id::Int
    dist::String
    fn::String
    x::Float64          # NaN when absent (special functions)
    params::Vector{Float64}
end

function load_cases(path::AbstractString)
    cases = Case[]
    if endswith(lowercase(path), ".tsv")
        for line in eachline(path)
            isempty(strip(line)) && continue
            f = split(line, '\t')
            x = isempty(f[4]) ? NaN : parse(Float64, f[4])
            ps = isempty(f[5]) ? Float64[] : [parse(Float64, s) for s in split(f[5], ',')]
            push!(cases, Case(parse(Int, f[1]), String(f[2]), String(f[3]), x, ps))
        end
    else
        for c in JSON.parsefile(path)
            x = c["x"] === nothing ? NaN : Float64(c["x"])
            push!(cases, Case(Int(c["id"]), String(c["dist"]), String(c["fn"]), x,
                              Float64[Float64(v) for v in c["params"]]))
        end
    end
    cases
end

const DISCRETE = ("binomial", "poisson")

function make_dist(d::String, p::Vector{Float64})
    d == "normal"   && return Normal(p[1], p[2])
    d == "t"        && return TDist(p[1])
    d == "chi2"     && return Chisq(p[1])
    d == "gamma"    && return Gamma(p[1], p[2])          # (shape, scale) — same as the contract
    d == "f"        && return FDist(p[1], p[2])
    d == "beta"     && return Beta(p[1], p[2])
    d == "binomial" && return Binomial(Int(p[1]), p[2])
    d == "poisson"  && return Poisson(p[1])
    return nothing
end

# Returns `nothing` for unsupported cases (skipped entirely).
function evaluate(c::Case)
    p = c.params
    if c.dist == "special"
        f = c.fn
        f == "lgamma"         && return loggamma(p[1])
        f == "gamma"          && return gamma(p[1])
        f == "erf"            && return erf(p[1])
        f == "erfc"           && return erfc(p[1])
        f == "erfinv"         && return erfinv(p[1])
        f == "erfcinv"        && return erfcinv(p[1])
        f == "gammainc_lower" && return gamma_inc(p[1], p[2])[1]
        f == "gammainc_upper" && return gamma_inc(p[1], p[2])[2]
        f == "betainc"        && return beta_inc(p[2], p[3], p[1])[1]   # contract order (x,a,b)
        f == "lbeta"          && return logbeta(p[1], p[2])
        return nothing
    end
    disc = c.dist in DISCRETE
    (disc && c.fn == "ppf") && return nothing
    D = make_dist(c.dist, p)
    D === nothing && return nothing
    x = c.x
    # Discrete distributions: pass integer-valued x as Int (the natural call).
    xa = (disc && isinteger(x) && abs(x) < 2.0^62) ? Int(x) : x
    c.fn == "cdf" && return cdf(D, xa)
    c.fn == "sf"  && return ccdf(D, xa)
    c.fn == "pdf" && return pdf(D, xa)
    c.fn == "ppf" && return quantile(D, x)
    return nothing
end

fmt(v::Real) = (v = Float64(v); isnan(v) ? "\"NaN\"" : isinf(v) ? (v > 0 ? "\"Inf\"" : "\"-Inf\"") : repr(v))

function main(args)
    length(args) == 2 || error("usage: run.jl <cases.json|cases.tsv> <out.json>")
    cases = load_cases(args[1])
    parts = String[]
    for c in cases
        s = try
            v = evaluate(c)
            v === nothing ? nothing : fmt(v)
        catch e
            msg = sprint(showerror, e)
            msg = first(split(msg, '\n'))
            JSON.json("ERR:" * string(nameof(typeof(e))) * " " * msg)
        end
        s === nothing && continue
        push!(parts, "\"$(c.id)\":" * s)
    end
    open(args[2], "w") do io
        print(io, "{", join(parts, ","), "}")
    end
end

main(ARGS)
