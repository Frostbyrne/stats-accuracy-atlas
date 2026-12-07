#:package MathNet.Numerics@5.0.0
#:property PublishAot=false
// Math.NET: Gamma(shape 0.01, rate 1) CDF at its 70th percentile x = 1.8309524563808333e-16 returns 0 (true 0.7).
// Run (.NET 10+ file-based app): cd repros/mathnet && dotnet run gamma-cdf-zero.cs
using System;
using System.Globalization;
using System.Reflection;
using MathNet.Numerics.Distributions;

const string CALL = "new Gamma(0.01, 1).CumulativeDistribution(1.8309524563808333e-16)";
const double TRUE_VALUE = 6.9999999999999996e-1; // mpmath, 60 digits, rounded to 17 significant digits (see ../truth.py)
const double THRESHOLD = 1e-8; // relative error above which the result counts as wrong

var inv = CultureInfo.InvariantCulture;
var version = typeof(Gamma).Assembly.GetCustomAttribute<AssemblyInformationalVersionAttribute>()?.InformationalVersion
              ?? typeof(Gamma).Assembly.GetName().Version?.ToString();
double got = new Gamma(0.01, 1).CumulativeDistribution(1.8309524563808333e-16);
double rel = Math.Abs(got - TRUE_VALUE) / Math.Abs(TRUE_VALUE);
bool bug = !double.IsFinite(got) || !(rel <= THRESHOLD);
Console.WriteLine(string.Join(" | ",
    "Math.NET Numerics " + version, CALL,
    "returned: " + got.ToString("E16", inv),
    "true: " + TRUE_VALUE.ToString("E16", inv),
    "rel.err: " + rel.ToString("E3", inv),
    bug ? "PASS-BUG-PRESENT" : "FAIL-NOT-REPRODUCED"));
