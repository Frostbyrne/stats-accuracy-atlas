//go:build ignore

// Gonum: Poisson (lambda = 0.01) survival P(X > 6) returns 0 (true 1.97e-18).
// Run: cd repros/gonum && go run poisson-survival-zero.go
package main

import (
	"fmt"
	"math"
	"runtime/debug"

	"gonum.org/v1/gonum/stat/distuv"
)

const CALL = "distuv.Poisson{Lambda: 0.01}.Survival(6)"
const TRUE_VALUE = 1.9668428025533502e-18 // mpmath, 60 digits, rounded to 17 significant digits (see ../truth.py)
const THRESHOLD = 1e-8 // relative error above which the result counts as wrong

func main() {
	got := distuv.Poisson{Lambda: 0.01}.Survival(6)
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
