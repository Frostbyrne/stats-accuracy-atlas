// Commons Math 3: Erf.erfcInv(1e-20) returns Infinity (true 6.6016).
// Run: see ../README.md (javac -cp commons-math3-3.6.1.jar ErfcInvInf.java && java -cp commons-math3-3.6.1.jar:. ErfcInvInf)
import org.apache.commons.math3.special.Erf;

public class ErfcInvInf {
    static final String CALL = "Erf.erfcInv(1e-20)";
    static final double TRUE_VALUE = 6.6015806223551426; // mpmath, 60 digits, rounded to 17 significant digits (see ../truth.py)
    static final double THRESHOLD = 1e-8; // relative error above which the result counts as wrong

    public static void main(String[] args) {
        String version = Erf.class.getPackage().getImplementationVersion();
        double got = Erf.erfcInv(1e-20);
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
