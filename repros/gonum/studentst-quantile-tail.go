//go:build ignore

// Gonum: Student t (nu = 1e5) quantile at p = 1e-30 returns -3.0e10 (true -11.468).
// Run: cd repros/gonum && go run studentst-quantile-tail.go
package main

import (
	"fmt"
	"math"
	"runtime/debug"

	"gonum.org/v1/gonum/stat/distuv"
)

const CALL = "distuv.StudentsT{Mu: 0, Sigma: 1, Nu: 1e5}.Quantile(1e-30)"
const TRUE_VALUE = -1.1467821021161701e+1 // mpmath, 60 digits, rounded to 17 significant digits (see ../truth.py)
const THRESHOLD = 1e-8 // relative error above which the result counts as wrong

func main() {
	got := distuv.StudentsT{Mu: 0, Sigma: 1, Nu: 1e5}.Quantile(1e-30)
	rel := math.Abs(got-TRUE_VALUE) / math.Abs(TRUE_VALUE)
	bug := math.IsNaN(got) || math.IsInf(got, 0) || !(rel <= THRESHOLD)
	verdict := "FAIL-NOT-REPRODUCED"
	if bug {
		verdict = "PASS-BUG-PRESENT"
	}
	fmt.Printf("%s %s | %s | returned: %.16e | true: %.16e | rel.err: %.3e | %s\n",
		"Gonum", func() string {
	if bi, ok := debug.ReadBuildInfo(); ok {
		for _, d := range bi.Deps {
			if d.Path == "gonum.org/v1/gonum" {
				return d.Version
			}
		}
	}
	return "unknown"
}(), CALL, got, float64(TRUE_VALUE), rel, verdict)
}
