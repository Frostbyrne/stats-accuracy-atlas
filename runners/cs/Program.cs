// Usage: dotnet run -c Release -- cases.tsv out.tsv   (Math.NET Numerics)
using System.Globalization;
using MathNet.Numerics;
using MathNet.Numerics.Distributions;

var inv = CultureInfo.InvariantCulture;
using var w = new StreamWriter(args[1]);
foreach (var line in File.ReadLines(args[0]))
{
    var t = line.Split('\t');
    double x = t[3] == "" ? double.NaN : double.Parse(t[3], inv);
    double[] p = t[4].Split(',').Select(s => double.Parse(s, inv)).ToArray();
    string v;
    try
    {
        double? r = Eval(t[1], t[2], x, p);
        if (r is null) continue;
        double d = r.Value;
        v = double.IsNaN(d) ? "nan" : double.IsPositiveInfinity(d) ? "inf" : double.IsNegativeInfinity(d) ? "-inf" : d.ToString("R", inv);
    }
    catch (Exception e)
    {
        v = "ERR:" + e.GetType().Name + " " + e.Message.Replace('\t', ' ').Replace('\n', ' ');
    }
    w.WriteLine(t[0] + "\t" + v);
}

static double? Eval(string dist, string fn, double x, double[] p)
{
    if (dist == "special")
        return fn switch
        {
            "lgamma" => SpecialFunctions.GammaLn(p[0]),
            "gamma" => SpecialFunctions.Gamma(p[0]),
            "erf" => SpecialFunctions.Erf(p[0]),
            "erfc" => SpecialFunctions.Erfc(p[0]),
            "erfinv" => SpecialFunctions.ErfInv(p[0]),
            "erfcinv" => SpecialFunctions.ErfcInv(p[0]),
            "gammainc_lower" => SpecialFunctions.GammaLowerRegularized(p[0], p[1]),
            "gammainc_upper" => SpecialFunctions.GammaUpperRegularized(p[0], p[1]),
            "betainc" => SpecialFunctions.BetaRegularized(p[1], p[2], p[0]),
            "lbeta" => SpecialFunctions.BetaLn(p[0], p[1]),
            _ => null,
        };
    IContinuousDistribution? c = dist switch
    {
        "normal" => new Normal(p[0], p[1]),
        "t" => new StudentT(0, 1, p[0]),
        "chi2" => new ChiSquared(p[0]),
        "gamma" => new Gamma(p[0], 1 / p[1]),
        "f" => new FisherSnedecor(p[0], p[1]),
        "beta" => new Beta(p[0], p[1]),
        _ => null,
    };
    if (c != null)
    {
        return fn switch
        {
            "cdf" => c.CumulativeDistribution(x),
            "pdf" => c.Density(x),
            "ppf" => c switch
            {
                Normal n => n.InverseCumulativeDistribution(x),
                StudentT s => s.InverseCumulativeDistribution(x),
                ChiSquared q => q.InverseCumulativeDistribution(x),
                Gamma g => g.InverseCumulativeDistribution(x),
                FisherSnedecor f => f.InverseCumulativeDistribution(x),
                Beta b => b.InverseCumulativeDistribution(x),
                _ => (double?)null,
            },
            _ => null,
        };
    }
    IDiscreteDistribution? d = dist switch
    {
        "binomial" => new Binomial(p[1], (int)p[0]),
        "poisson" => new Poisson(p[0]),
        _ => null,
    };
    if (d == null) return null;
    return fn switch
    {
        "cdf" => d.CumulativeDistribution(x),
        "pdf" => d.Probability((int)x),
        _ => null,
    };
}
