// Usage: runner <gonum|gomath> cases.json out.json
// gonum = gonum distuv + mathext; gomath = Go standard library math special functions
package main

import (
	"encoding/json"
	"fmt"
	"math"
	"os"
	"strconv"

	"gonum.org/v1/gonum/mathext"
	"gonum.org/v1/gonum/stat/distuv"
)

type Case struct {
	ID     int       `json:"id"`
	Dist   string    `json:"dist"`
	Params []float64 `json:"params"`
	Fn     string    `json:"fn"`
	X      *float64  `json:"x"`
}

type cont interface {
	CDF(float64) float64
	Survival(float64) float64
	Prob(float64) float64
	Quantile(float64) float64
}

type disc interface {
	CDF(float64) float64
	Survival(float64) float64
	Prob(float64) float64
}

func eval(c Case, mode string) (v float64, ok bool) {
	p := c.Params
	x := math.NaN()
	if c.X != nil {
		x = *c.X
	}
	var cd cont
	var dd disc
	switch c.Dist {
	case "normal":
		cd = distuv.Normal{Mu: p[0], Sigma: p[1]}
	case "t":
		cd = distuv.StudentsT{Mu: 0, Sigma: 1, Nu: p[0]}
	case "chi2":
		cd = distuv.ChiSquared{K: p[0]}
	case "gamma":
		cd = distuv.Gamma{Alpha: p[0], Beta: 1 / p[1]}
	case "f":
		cd = distuv.F{D1: p[0], D2: p[1]}
	case "beta":
		cd = distuv.Beta{Alpha: p[0], Beta: p[1]}
	case "binomial":
		dd = distuv.Binomial{N: p[0], P: p[1]}
	case "poisson":
		dd = distuv.Poisson{Lambda: p[0]}
	case "special":
		if mode == "gomath" {
			switch c.Fn {
			case "lgamma":
				l, _ := math.Lgamma(p[0])
				return l, true
			case "gamma":
				return math.Gamma(p[0]), true
			case "erf":
				return math.Erf(p[0]), true
			case "erfc":
				return math.Erfc(p[0]), true
			case "erfinv":
				return math.Erfinv(p[0]), true
			case "erfcinv":
				return math.Erfcinv(p[0]), true
			}
			return 0, false
		}
		switch c.Fn {
		case "gammainc_lower":
			return mathext.GammaIncReg(p[0], p[1]), true
		case "gammainc_upper":
			return mathext.GammaIncRegComp(p[0], p[1]), true
		case "betainc":
			return mathext.RegIncBeta(p[1], p[2], p[0]), true
		case "lbeta":
			return mathext.Lbeta(p[0], p[1]), true
		}
		return 0, false
	}
	if mode == "gomath" {
		return 0, false
	}
	if cd != nil {
		switch c.Fn {
		case "cdf":
			return cd.CDF(x), true
		case "sf":
			return cd.Survival(x), true
		case "pdf":
			return cd.Prob(x), true
		case "ppf":
			return cd.Quantile(x), true
		}
	}
	if dd != nil {
		switch c.Fn {
		case "cdf":
			return dd.CDF(x), true
		case "sf":
			return dd.Survival(x), true
		case "pdf":
			return dd.Prob(x), true
		}
	}
	return 0, false
}

func main() {
	// Usage: runner [gonum|gomath] cases.json out.json
	mode := os.Args[1]
	b, _ := os.ReadFile(os.Args[2])
	var cases []Case
	if err := json.Unmarshal(b, &cases); err != nil {
		panic(err)
	}
	out := map[string]any{}
	for _, c := range cases {
		func() {
			defer func() {
				if r := recover(); r != nil {
					out[strconv.Itoa(c.ID)] = fmt.Sprintf("ERR:panic %v", r)
				}
			}()
			v, ok := eval(c, mode)
			if !ok {
				return
			}
			if math.IsNaN(v) || math.IsInf(v, 0) {
				out[strconv.Itoa(c.ID)] = fmt.Sprint(v)
			} else {
				out[strconv.Itoa(c.ID)] = v
			}
		}()
	}
	ob, _ := json.Marshal(out)
	os.WriteFile(os.Args[3], ob, 0o644)
}
