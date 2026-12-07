// Commons Math 3: Gamma(shape 0.01, scale 1) density at x = 1.8309524563808333e-16 (the 70th percentile) returns 0 (true 3.823e13).
// Run: see ../README.md (javac -cp commons-math3-3.6.1.jar GammaDensityZero.java && java -cp commons-math3-3.6.1.jar:. GammaDensityZero)
import org.apache.commons.math3.distribution.GammaDistribution;

public class GammaDensityZero {
    static final String CALL = "new GammaDistribution(0.01, 1).density(1.8309524563808333e-16)";
    static final double TRUE_VALUE = 3.8231467865837455e+13; // mpmath, 60 digits, rounded to 17 significant digits (see ../truth.py)
    static final double THRESHOLD = 1e-8; // relative error above which the result counts as wrong

    public static void main(String[] args) {
        String version = GammaDistribution.class.getPackage().getImplementationVersion();
        double got = new GammaDistribution(0.01, 1).density(1.8309524563808333e-16);
        double rel = Math.abs(got - TRUE_VALUE) / Math.abs(TRUE_VALUE);
        boolean bug = Double.isNaN(got) || Double.isInfinite(got) || !(rel <= THRESHOLD);
        System.out.println(String.join(" | ",
            "Commons Math " + version, CALL,
            "returned: " + String.format("%.16e", got),
            "true: " + String.format("%.16e", TRUE_VALUE),
            "rel.err: " + String.format("%.3e", rel),
            bug ? "PASS-BUG-PRESENT" : "FAIL-NOT-REPRODUCED"));
    }
}
