//go:build ignore

// Go standard library: math.Erfcinv(1e-20) returns +Inf (true 6.6016).
// Run: cd repros/go-math && go run erfcinv-inf.go
package main

import (
	"fmt"
	"math"
	"runtime"
)

const CALL = "math.Erfcinv(1e-20)"
const TRUE_VALUE = 6.6015806223551426 // mpmath, 60 digits, rounded to 17 significant digits (see ../truth.py)
const THRESHOLD = 1e-8 // relative error above which the result counts as wrong

func main() {
	got := math.Erfcinv(1e-20)
	rel := math.Abs(got-TRUE_VALUE) / math.Abs(TRUE_VALUE)
	bug := math.IsNaN(got) || math.IsInf(got, 0) || !(rel <= THRESHOLD)
	verdict := "FAIL-NOT-REPRODUCED"
	if bug {
		verdict = "PASS-BUG-PRESENT"
	}
	fmt.Printf("%s %s | %s | returned: %.16e | true: %.16e | rel.err: %.3e | %s\n",
		"Go math (stdlib)", runtime.Version(), CALL, got, float64(TRUE_VALUE), rel, verdict)
}
