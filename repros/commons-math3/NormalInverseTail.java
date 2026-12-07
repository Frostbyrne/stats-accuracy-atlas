// Commons Math 3: standard normal quantile at p = 1e-30 returns -Infinity (true -11.464).
// Run: see ../README.md (javac -cp commons-math3-3.6.1.jar NormalInverseTail.java && java -cp commons-math3-3.6.1.jar:. NormalInverseTail)
import org.apache.commons.math3.distribution.NormalDistribution;

public class NormalInverseTail {
    static final String CALL = "new NormalDistribution(0, 1).inverseCumulativeProbability(1e-30)";
    static final double TRUE_VALUE = -1.1464024688443616e+1; // mpmath, 60 digits, rounded to 17 significant digits (see ../truth.py)
    static final double THRESHOLD = 1e-8; // relative error above which the result counts as wrong

    public static void main(String[] args) {
        String version = NormalDistribution.class.getPackage().getImplementationVersion();
        double got = new NormalDistribution(0, 1).inverseCumulativeProbability(1e-30);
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
