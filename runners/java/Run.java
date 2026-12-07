// Usage: java -cp 'lib/*:.' Run <math3|cstat> cases.tsv out.tsv
// cases.tsv: id \t dist \t fn \t x \t p1,p2,...
import java.io.*;
import java.nio.file.*;
import java.util.*;

public class Run {
    interface F { Double eval(String dist, String fn, double x, double[] p); }

    static Double math3(String dist, String fn, double x, double[] p) {
        if (dist.equals("special")) {
            switch (fn) {
                case "lgamma": return org.apache.commons.math3.special.Gamma.logGamma(p[0]);
                case "gamma": return org.apache.commons.math3.special.Gamma.gamma(p[0]);
                case "erf": return org.apache.commons.math3.special.Erf.erf(p[0]);
                case "erfc": return org.apache.commons.math3.special.Erf.erfc(p[0]);
                case "erfinv": return org.apache.commons.math3.special.Erf.erfInv(p[0]);
                case "erfcinv": return org.apache.commons.math3.special.Erf.erfcInv(p[0]);
                case "gammainc_lower": return org.apache.commons.math3.special.Gamma.regularizedGammaP(p[0], p[1]);
                case "gammainc_upper": return org.apache.commons.math3.special.Gamma.regularizedGammaQ(p[0], p[1]);
                case "betainc": return org.apache.commons.math3.special.Beta.regularizedBeta(p[0], p[1], p[2]);
                case "lbeta": return org.apache.commons.math3.special.Beta.logBeta(p[0], p[1]);
            }
            return null;
        }
        org.apache.commons.math3.distribution.RealDistribution c = null;
        org.apache.commons.math3.distribution.IntegerDistribution d = null;
        switch (dist) {
            case "normal": c = new org.apache.commons.math3.distribution.NormalDistribution(p[0], p[1]); break;
            case "t": c = new org.apache.commons.math3.distribution.TDistribution(p[0]); break;
            case "chi2": c = new org.apache.commons.math3.distribution.ChiSquaredDistribution(p[0]); break;
            case "gamma": c = new org.apache.commons.math3.distribution.GammaDistribution(p[0], p[1]); break;
            case "f": c = new org.apache.commons.math3.distribution.FDistribution(p[0], p[1]); break;
            case "beta": c = new org.apache.commons.math3.distribution.BetaDistribution(p[0], p[1]); break;
            case "binomial": d = new org.apache.commons.math3.distribution.BinomialDistribution((int) p[0], p[1]); break;
            case "poisson": d = new org.apache.commons.math3.distribution.PoissonDistribution(p[0]); break;
            default: return null;
        }
        if (c != null) {
            switch (fn) {
                case "cdf": return c.cumulativeProbability(x);
                case "pdf": return c.density(x);
                case "ppf": return c.inverseCumulativeProbability(x);
            }
        } else {
            switch (fn) {
                case "cdf": return d.cumulativeProbability((int) x);
                case "pdf": return d.probability((int) x);
            }
        }
        return null;
    }

    static Double cstat(String dist, String fn, double x, double[] p) {
        if (dist.equals("special")) {
            switch (fn) {
                case "lgamma": return org.apache.commons.numbers.gamma.LogGamma.value(p[0]);
                case "gamma": return org.apache.commons.numbers.gamma.Gamma.value(p[0]);
                case "erf": return org.apache.commons.numbers.gamma.Erf.value(p[0]);
                case "erfc": return org.apache.commons.numbers.gamma.Erfc.value(p[0]);
                case "erfinv": return org.apache.commons.numbers.gamma.InverseErf.value(p[0]);
                case "erfcinv": return org.apache.commons.numbers.gamma.InverseErfc.value(p[0]);
                case "gammainc_lower": return org.apache.commons.numbers.gamma.RegularizedGamma.P.value(p[0], p[1]);
                case "gammainc_upper": return org.apache.commons.numbers.gamma.RegularizedGamma.Q.value(p[0], p[1]);
                case "betainc": return org.apache.commons.numbers.gamma.RegularizedBeta.value(p[0], p[1], p[2]);
                case "lbeta": return org.apache.commons.numbers.gamma.LogBeta.value(p[0], p[1]);
            }
            return null;
        }
        org.apache.commons.statistics.distribution.ContinuousDistribution c = null;
        org.apache.commons.statistics.distribution.DiscreteDistribution d = null;
        switch (dist) {
            case "normal": c = org.apache.commons.statistics.distribution.NormalDistribution.of(p[0], p[1]); break;
            case "t": c = org.apache.commons.statistics.distribution.TDistribution.of(p[0]); break;
            case "chi2": c = org.apache.commons.statistics.distribution.ChiSquaredDistribution.of(p[0]); break;
            case "gamma": c = org.apache.commons.statistics.distribution.GammaDistribution.of(p[0], p[1]); break;
            case "f": c = org.apache.commons.statistics.distribution.FDistribution.of(p[0], p[1]); break;
            case "beta": c = org.apache.commons.statistics.distribution.BetaDistribution.of(p[0], p[1]); break;
            case "binomial": d = org.apache.commons.statistics.distribution.BinomialDistribution.of((int) p[0], p[1]); break;
            case "poisson": d = org.apache.commons.statistics.distribution.PoissonDistribution.of(p[0]); break;
            default: return null;
        }
        if (c != null) {
            switch (fn) {
                case "cdf": return c.cumulativeProbability(x);
                case "sf": return c.survivalProbability(x);
                case "pdf": return c.density(x);
                case "ppf": return c.inverseCumulativeProbability(x);
            }
        } else {
            switch (fn) {
                case "cdf": return d.cumulativeProbability((int) x);
                case "sf": return d.survivalProbability((int) x);
                case "pdf": return d.probability((int) x);
            }
        }
        return null;
    }

    public static void main(String[] a) throws Exception {
        F f = a[0].equals("math3") ? Run::math3 : Run::cstat;
        try (PrintWriter out = new PrintWriter(new FileWriter(a[2]))) {
            for (String line : Files.readAllLines(Paths.get(a[1]))) {
                String[] t = line.split("\t", -1);
                double x = t[3].isEmpty() ? Double.NaN : Double.parseDouble(t[3]);
                double[] p = Arrays.stream(t[4].split(",")).mapToDouble(Double::parseDouble).toArray();
                String v;
                try {
                    Double r = f.eval(t[1], t[2], x, p);
                    if (r == null) continue;
                    v = Double.isFinite(r) ? Double.toString(r) : (r.isNaN() ? "nan" : (r > 0 ? "inf" : "-inf"));
                } catch (Throwable e) {
                    v = "ERR:" + e.getClass().getSimpleName() + " " + String.valueOf(e.getMessage()).replace('\t', ' ').replace('\n', ' ');
                }
                out.println(t[0] + "\t" + v);
            }
        }
    }
}
