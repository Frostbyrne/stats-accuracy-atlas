#!/usr/bin/env python3
"""Generate the data-driven parts of the Atlas preprint -> paper/generated/*.tex

Every number quoted in paper/atlas.tex comes from the macros written here, so the paper can be
regenerated unchanged when libraries are added or a weekly run changes the results.

Usage (from anywhere; paths default to the repository layout):
    python paper/make_tables.py [--data site/data.json] [--verification verification.json]
                                [--history history.jsonl] [--ref ref.py] [--out paper/generated]

Only the Python standard library is needed.

Outputs
    macros.tex     \\newcommand definitions for every number cited in the text
    summary.tex    per-library summary table (tabular only; the float/caption lives in atlas.tex)
    heatmap.tex    minimum correct digits per (function, library), core tier
    failures.tex   headline core-tier failures, worst first, one or two per library
    libraries.tex  itemized list of the libraries, languages and versions tested
"""
import argparse
import json
import math
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---------------------------------------------------------------------------------------------
# Method constants. These mirror the code of the harness (analyze.py:tier(), gen_cases.py) and are
# not stored in data.json. If the harness changes them, change them here too.
TIER = {
    "core_result_min": 1e-30,     # results below this are "extreme"
    "core_arg_max": 1e30,         # arguments above this are "extreme"
    "core_p_min": 1e-30,          # quantiles at p below this are "extreme"
    "core_upper_gap": 1e-5,       # quantiles at p with 1 - p below this are "extreme"
}
# Historical facts about the harness that are not recorded in any data file.
HISTORICAL = {
    "ref_bugs_found_by_controls": 3,  # README.md, "Validation of the harness itself"
    "verification_dps": 80,           # VERIFICATION.md: independent references at 80 digits
}
# ---------------------------------------------------------------------------------------------

DIST_NAMES = {
    "normal": "Normal", "t": "Student $t$", "chi2": "$\\chi^2$", "gamma": "Gamma", "f": "$F$",
    "beta": "Beta", "binomial": "Binomial", "poisson": "Poisson", "special": "special",
}
DIST_MATH = {  # same names, for use inside math mode
    "normal": "\\mathrm{Normal}", "t": "t", "chi2": "\\chi^2", "gamma": "\\mathrm{Gamma}", "f": "F",
    "beta": "\\mathrm{Beta}", "binomial": "\\mathrm{Binomial}", "poisson": "\\mathrm{Poisson}",
}
FN_NAMES = {"cdf": "cdf", "sf": "sf", "pdf": "pdf", "ppf": "ppf"}
DISCRETE = {"binomial", "poisson"}
NUMWORDS = ["Zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine"]


def note_mark(note):
    """Site annotations come in two kinds: limitations the library documents itself (dagger) and
    known, already-reported upstream bugs (double dagger)."""
    return "$^\\ddagger$" if note.lower().startswith("known upstream") else "$^\\dagger$"


def tex_escape(s):
    s = str(s)
    rep = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_",
           "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}
    return "".join(rep.get(ch, ch) for ch in s)


def macro_key(key):
    """Library key -> letters-only CamelCase fragment usable in a macro name (math3 -> MathThree)."""
    out = []
    for ch in str(key):
        if ch.isdigit():
            out.append(NUMWORDS[int(ch)])
        elif ch.isalpha():
            out.append(ch)
    s = "".join(out)
    return s[:1].upper() + s[1:]


def fmt_int(n):
    """2784 -> 2{,}784 (thin, unambiguous thousands separator in math and text)."""
    s = f"{int(n):,}"
    return s.replace(",", "{,}")


def sci(v, prec=3):
    """Float -> LaTeX math string (without $), e.g. 1.2\\times10^{-8}."""
    if v is None:
        return "\\infty"
    if isinstance(v, str):
        return "\\mathrm{" + tex_escape(v) + "}"
    if v == 0:
        return "0"
    if not math.isfinite(v):
        return "\\infty" if v > 0 else "-\\infty"
    e = int(math.floor(math.log10(abs(v))))
    if -3 <= e <= 4:
        s = f"{v:.{prec + 1}g}"
        return s
    m = v / 10 ** e
    ms = f"{m:.{prec}g}"
    if ms in ("1", "-1"):
        return ("-" if v < 0 else "") + f"10^{{{e}}}"
    if ms in ("10", "-10"):
        return ("-" if v < 0 else "") + f"10^{{{e + 1}}}"
    return f"{ms}\\times10^{{{e}}}"


def pow10(v):
    """Exact power of ten -> 10^{k} string (math mode, no $)."""
    k = round(math.log10(v))
    return f"10^{{{k}}}"


def digits(e):
    """Same definition as analyze.py: correct digits from relative error, capped at 17."""
    if e is None:
        return 0.0
    if e <= 1e-17:
        return 17.0
    return max(0.0, -math.log10(e)) if math.isfinite(e) else 0.0


def join_names(names):
    names = list(names)
    if not names:
        return "none"
    if len(names) == 1:
        return names[0]
    if len(names) == 2:
        return f"{names[0]} and {names[1]}"
    return ", ".join(names[:-1]) + ", and " + names[-1]


def got_tex(got):
    if isinstance(got, str):
        g = got.strip()
        low = g.lower()
        if low.startswith("err"):
            return "\\textit{exception}"
        if low in ("nan",):
            return "\\textbf{NaN}"
        if low in ("inf", "+inf", "infinity", "+infinity"):
            return "$+\\infty$"
        if low in ("-inf", "-infinity"):
            return "$-\\infty$"
        return "\\texttt{" + tex_escape(g[:20]) + "}"
    if got == 0:
        return "$\\mathbf{0}$"
    return "$" + sci(got, 4) + "$"


def params_tex(params):
    return ", ".join(sci(p, 4) if isinstance(p, float) and (abs(p) >= 1e5 or (p != 0 and abs(p) < 1e-3))
                     else (str(int(p)) if float(p).is_integer() else repr(p)) for p in params)


def call_tex(c):
    """Human-readable, language-neutral description of one case."""
    if c["dist"] == "special":
        return "\\texttt{" + tex_escape(c["fn"]) + "}$(" + params_tex(c["params"]) + ")$"
    d = DIST_MATH.get(c["dist"], "\\mathrm{" + tex_escape(c["dist"]) + "}")
    x = c["x"]
    if c["fn"] == "ppf":
        arg = "p=" + sci(x, 4)
    else:
        arg = "x=" + (str(int(x)) if c["dist"] in DISCRETE else sci(x, 6))
    return f"${d}({params_tex(c['params'])})$ {FN_NAMES[c['fn']]} at ${arg}$"


def floats_eq(a, b):
    if a is None or b is None:
        return a is None and b is None
    try:
        return float(a) == float(b)
    except (TypeError, ValueError):
        return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=os.path.join(ROOT, "site", "data.json"))
    ap.add_argument("--verification", default=os.path.join(ROOT, "verification.json"))
    ap.add_argument("--history", default=os.path.join(ROOT, "history.jsonl"))
    ap.add_argument("--ref", default=os.path.join(ROOT, "ref.py"))
    ap.add_argument("--out", default=os.path.join(ROOT, "paper", "generated"))
    ap.add_argument("--per-lib", type=int, default=2, help="headline failures per library")
    a = ap.parse_args()

    D = json.load(open(a.data))
    V = json.load(open(a.verification)) if os.path.exists(a.verification) else []
    H = [json.loads(l) for l in open(a.history) if l.strip()] if os.path.exists(a.history) else []
    os.makedirs(a.out, exist_ok=True)

    cases = D["cases"]
    byid = {c["id"]: c for c in cases}
    libs = D["libs"]
    groups = D["groups"]
    good_tol, warn_tol = D["thresholds"]["good"], D["thresholds"]["warn"]

    ref_dps = None
    if os.path.exists(a.ref):
        m = re.search(r"mp\.mp\.dps\s*=\s*(\d+)", open(a.ref).read())
        ref_dps = int(m.group(1)) if m else None

    M = {}  # macro name -> LaTeX replacement text

    # ----------------------------------------------------------------- benchmark design
    dists = sorted({c["dist"] for c in cases if c["dist"] != "special"})
    psets = {(c["dist"], tuple(c["params"])) for c in cases if c["dist"] != "special"}
    special_fns = sorted({c["fn"] for c in cases if c["dist"] == "special"})
    pgrid = sorted({c["x"] for c in cases if c["fn"] == "ppf"})
    M["NCases"] = fmt_int(len(cases))
    M["NCoreCases"] = fmt_int(sum(c["tier"] == "core" for c in cases))
    M["NExtremeCases"] = fmt_int(sum(c["tier"] == "extreme" for c in cases))
    M["NDists"] = str(len(dists))
    M["NContDists"] = str(len([d for d in dists if d not in DISCRETE]))
    M["NDiscDists"] = str(len([d for d in dists if d in DISCRETE]))
    M["NParamSets"] = str(len(psets))
    M["NSpecialFns"] = str(len(special_fns))
    M["NSpecialCases"] = fmt_int(sum(c["dist"] == "special" for c in cases))
    M["NGroups"] = str(len(groups))
    M["NPGrid"] = str(len(pgrid))
    M["PGridMin"] = "\\ensuremath{" + pow10(min(pgrid)) + "}"
    M["PGridMaxGap"] = "\\ensuremath{" + pow10(1 - max(pgrid)) + "}"  # 1 - max p
    eps_near_one = 2.0 ** -53  # spacing of doubles just below 1 is 2^-53; just above 1 it is 2^-52
    M["UpperGapDigits"] = str(round(math.log10(TIER["core_upper_gap"] / (2 * eps_near_one))))
    M["PGridMaxGapDigits"] = str(round(math.log10((1 - max(pgrid)) / (2 * eps_near_one))))
    M["NUpperPpf"] = fmt_int(sum(c["fn"] == "ppf" and 1 - c["x"] < TIER["core_upper_gap"] for c in cases))
    M["RefDigits"] = str(ref_dps) if ref_dps else "50"
    M["VerifDigits"] = str(HISTORICAL["verification_dps"])
    M["GoodTol"] = "\\ensuremath{" + pow10(good_tol) + "}"
    M["WarnTol"] = "\\ensuremath{" + pow10(warn_tol) + "}"
    M["GoodDigits"] = str(round(-math.log10(good_tol)))
    M["WarnDigits"] = str(round(-math.log10(warn_tol)))
    M["CoreResultMin"] = "\\ensuremath{" + pow10(TIER["core_result_min"]) + "}"
    M["CoreArgMax"] = "\\ensuremath{" + pow10(TIER["core_arg_max"]) + "}"
    M["CorePMin"] = "\\ensuremath{" + pow10(TIER["core_p_min"]) + "}"
    M["CoreUpperGap"] = "\\ensuremath{" + pow10(TIER["core_upper_gap"]) + "}"
    M["RunDate"] = tex_escape(D.get("generated") or "unknown date")
    M["RepoURL"] = "\\url{" + (D.get("repo") or "https://github.com/Frostbyrne/stats-accuracy-atlas") + "}"

    # ----------------------------------------------------------------- libraries
    langs = sorted({L["lang"] for L in libs} - {"Spreadsheet"})
    M["NLibs"] = str(len(libs))
    M["NLangs"] = str(len(langs))
    M["LangList"] = tex_escape(join_names(langs))
    M["SpreadsheetClause"] = (" plus a spreadsheet application (LibreOffice Calc)"
                              if any(L["lang"] == "Spreadsheet" for L in libs) else "")
    rows_all = sum(L["n_core"] + L["n_extreme"] for L in libs)
    M["NEvaluations"] = fmt_int(rows_all)
    M["NCoreEvaluations"] = fmt_int(sum(L["n_core"] for L in libs))
    M["NCoreWrongTotal"] = fmt_int(sum(L["core_bad"] for L in libs))
    M["NCoreDegradedTotal"] = fmt_int(sum(L["n_core"] - L["core_good"] - L["core_bad"] for L in libs))

    def rate(L):
        return 100.0 * L["core_bad"] / L["n_core"] if L["n_core"] else 0.0

    zero = [L for L in libs if L["core_bad"] == 0 and L["n_core"] > 0]
    M["NZeroWrongLibs"] = str(len(zero))
    M["ZeroWrongLibs"] = tex_escape(join_names(L["name"] for L in zero))
    withbad = [L for L in libs if L["core_bad"] > 0]
    M["NLibsWithWrong"] = str(len(withbad))
    if withbad:
        worst = max(withbad, key=rate)
        best = min(withbad, key=rate)
        M["MaxWrongRateLib"] = tex_escape(worst["name"])
        M["MaxWrongRate"] = f"{rate(worst):.1f}"
        M["MinNonzeroWrongRateLib"] = tex_escape(best["name"])
        M["MinNonzeroWrongRate"] = f"{rate(best):.1f}"
    else:
        for k in ("MaxWrongRateLib", "MinNonzeroWrongRateLib"):
            M[k] = "none"
        M["MaxWrongRate"] = M["MinNonzeroWrongRate"] = "0"
    meds = [L for L in libs if L["median_digits"] is not None]
    if meds:
        hi = max(meds, key=lambda L: L["median_digits"])
        lo = min(meds, key=lambda L: L["median_digits"])
        M["MaxMedianDigits"], M["MaxMedianDigitsLib"] = f"{hi['median_digits']:.1f}", tex_escape(hi["name"])
        M["MinMedianDigits"], M["MinMedianDigitsLib"] = f"{lo['median_digits']:.1f}", tex_escape(lo["name"])
    # full-coverage libraries: evaluated on every core case
    ncore_all = sum(c["tier"] == "core" for c in cases)
    full = [L for L in libs if L["n_core"] == ncore_all]
    M["NFullCoverageLibs"] = str(len(full))
    M["FullCoverageLibs"] = tex_escape(join_names(L["name"] for L in full))

    # libraries that offer distribution functions but no survival function at all
    def has(L, suffix):
        return any(g.endswith(suffix) and not g.startswith("special.") for g in L["groups"])
    nosf = [L for L in libs if (has(L, ".cdf") or has(L, ".ppf")) and not has(L, ".sf")]
    M["NNoSfLibs"] = str(len(nosf))
    M["NoSfLibs"] = tex_escape(join_names(L["name"] for L in nosf))
    M["NSfLibs"] = str(len([L for L in libs if has(L, ".sf")]))
    M["NNoDistLibs"] = str(len([L for L in libs if not has(L, ".cdf") and not has(L, ".ppf")]))

    # documented limitations (library-documented, labelled on the site)
    note_pairs = [(L["name"], g) for L in libs for g in L.get("notes", {})]
    doc_pairs = [(L["name"], g) for L in libs for g, n in L.get("notes", {}).items() if "ddagger" not in note_mark(n)]
    known_pairs = [(L["name"], g) for L in libs for g, n in L.get("notes", {}).items() if "ddagger" in note_mark(n)]
    M["NNoteGroups"] = str(len(note_pairs))
    M["NDocLimitGroups"] = str(len(doc_pairs))
    M["NDocLimitLibs"] = str(len({n for n, _ in doc_pairs}))
    M["DocLimitLibs"] = tex_escape(join_names(sorted({n for n, _ in doc_pairs}, key=[L["name"] for L in libs].index)))
    sentences = []
    for L in libs:
        kn = [(g, n) for g, n in L.get("notes", {}).items() if "ddagger" in note_mark(n)]
        if not kn:
            continue
        texts = sorted({n for _, n in kn})
        sentences.append(f"In {tex_escape(L['name'])}, {len(kn)} (distribution, function) group"
                         f"{'s are' if len(kn) != 1 else ' is'} annotated as a known upstream issue: "
                         + "; ".join("``" + tex_escape(t.rstrip(".")) + "''" for t in texts))
    M["KnownIssueText"] = (". ".join(sentences) + ".").replace("''.", ".''") if sentences else \
        "No failure in the current snapshot is annotated as a known upstream issue."
    M["NKnownIssueGroups"] = str(len(known_pairs))
    M["NKnownIssueLibs"] = str(len({n for n, _ in known_pairs}))

    # extreme tier
    M["NExtremeEvaluations"] = fmt_int(sum(L["n_extreme"] for L in libs))
    M["NExtremeGoodTotal"] = fmt_int(sum(L["ext_good"] for L in libs))

    # per-library macros
    for L in libs:
        k = "Lib" + macro_key(L["key"])
        warn = L["n_core"] - L["core_good"] - L["core_bad"]
        M[k + "Name"] = tex_escape(L["name"])
        M[k + "Lang"] = tex_escape(L["lang"])
        M[k + "Version"] = tex_escape(L["version"] or "n/a")
        M[k + "NCore"] = fmt_int(L["n_core"])
        M[k + "CoreGood"] = fmt_int(L["core_good"])
        M[k + "CoreWarn"] = fmt_int(warn)
        M[k + "CoreBad"] = fmt_int(L["core_bad"])
        M[k + "CoreBadPct"] = f"{rate(L):.1f}"
        M[k + "MedianDigits"] = f"{L['median_digits']:.1f}" if L["median_digits"] is not None else "n/a"
        M[k + "NExtreme"] = fmt_int(L["n_extreme"])
        M[k + "ExtGood"] = fmt_int(L["ext_good"])

    # ----------------------------------------------------------------- verification
    verdicts = [v.get("verdict", "") for v in V]
    M["NClaims"] = str(len(V))
    M["NConfirmed"] = str(sum(v == "CONFIRMED" for v in verdicts))
    M["NDocumented"] = str(sum(v == "DOCUMENTED-LIMITATION" for v in verdicts))
    M["NNotReproduced"] = str(sum(v == "NOT-REPRODUCED" for v in verdicts))
    M["NMisattributed"] = str(sum("MISATTRIBUTED" in (v.get("note") or "").upper() for v in V))
    M["NWrongRefs"] = str(sum("WRONG" in v and "REF" in v for v in verdicts))
    M["NClaimLibs"] = str(len({v.get("library") for v in V}))
    M["NRefBugsDev"] = str(HISTORICAL["ref_bugs_found_by_controls"])
    # second verification round: libraries added later (runners/<lib>/verification.json)
    import glob
    V2 = []
    for f in sorted(glob.glob(os.path.join(ROOT, "runners", "*", "verification.json"))):
        d = json.load(open(f))
        V2 += d["items"] if isinstance(d, dict) else d
    v2 = [v.get("verdict", "") for v in V2]
    M["NClaimsTwo"] = str(len(V2))
    M["NClaimLibsTwo"] = str(len(glob.glob(os.path.join(ROOT, "runners", "*", "verification.json"))))
    M["NConfirmedTwo"] = str(sum(v == "CONFIRMED" for v in v2))
    M["NDocumentedTwo"] = str(sum(v == "DOCUMENTED-LIMITATION" for v in v2))
    M["NNotReproducedTwo"] = str(sum(v in ("NOT-REPRODUCED", "HARNESS-ERROR", "REFERENCE-WRONG") for v in v2))

    # ----------------------------------------------------------------- history
    dates = [h.get("date", "") for h in H]
    M["NHistoryRuns"] = str(len(H))
    M["NHistoryDates"] = str(len(set(dates)))
    M["HistoryFirst"] = tex_escape(min(dates) if dates else "n/a")
    M["HistoryLast"] = tex_escape(max(dates) if dates else "n/a")

    with open(os.path.join(a.out, "macros.tex"), "w") as f:
        f.write("% Generated by paper/make_tables.py -- do not edit by hand.\n")
        for k in sorted(M):
            assert re.fullmatch(r"[A-Za-z]+", k), k
            f.write(f"\\newcommand{{\\{k}}}{{{M[k]}}}\n")

    # ----------------------------------------------------------------- summary table
    order = sorted(libs, key=lambda L: (rate(L), -(L["median_digits"] or 0), L["name"]))
    lines = ["% Generated by paper/make_tables.py -- do not edit by hand.",
             "\\begin{tabular}{llrrrrrrr}", "\\toprule",
             "Library & Lang. & Version & Core $n$ & Good & Degr. & Wrong & Wrong \\% & Med.\\ dig. \\\\",
             "\\midrule"]
    for L in order:
        warn = L["n_core"] - L["core_good"] - L["core_bad"]
        md = f"{L['median_digits']:.1f}" if L["median_digits"] is not None else "--"
        lines.append(f"{tex_escape(L['name'])} & {tex_escape(L['lang'])} & {tex_escape(L['version'])} & "
                     f"{fmt_int(L['n_core'])} & {fmt_int(L['core_good'])} & {fmt_int(warn)} & "
                     f"{fmt_int(L['core_bad'])} & {rate(L):.1f} & {md} \\\\")
    lines += ["\\bottomrule", "\\end{tabular}"]
    open(os.path.join(a.out, "summary.tex"), "w").write("\n".join(lines) + "\n")

    # ----------------------------------------------------------------- heatmap
    good_d, warn_d = -math.log10(good_tol), -math.log10(warn_tol)
    lines = ["% Generated by paper/make_tables.py -- do not edit by hand.",
             "\\setlength{\\tabcolsep}{2.2pt}",
             "\\begin{tabular}{l" + "c" * len(libs) + "}", "\\toprule",
             "Function & " + " & ".join("\\rotatebox{90}{" + tex_escape(L["name"]) + "}" for L in libs) + " \\\\",
             "\\midrule"]
    prev = None
    for g in groups:
        dist, fn = g.split(".", 1)
        if prev is not None and dist != prev:
            lines.append("\\addlinespace[2pt]")
        prev = dist
        label = (DIST_NAMES.get(dist, tex_escape(dist)) + " " + fn) if dist != "special" else \
            "\\texttt{" + tex_escape(fn) + "}"
        cells = []
        for L in libs:
            s = L["groups"].get(g)
            if s is None:
                cells.append("\\cellcolor{black!6}{\\color{black!45}--}")
                continue
            if s["worst"] is None:  # only extreme-tier cases in this group
                cells.append("\\cellcolor{black!6}{\\color{black!45}e}")
                continue
            dg = digits(s["worst"][1])
            if dg >= good_d:
                col = "green!22"
            elif dg >= warn_d:
                col = "yellow!45"
            else:
                col = "red!35"
            txt = str(int(math.floor(dg + 1e-9)))
            if g in L.get("notes", {}):
                txt += note_mark(L["notes"][g])
            cells.append(f"\\cellcolor{{{col}}}{txt}")
        lines.append(label + " & " + " & ".join(cells) + " \\\\")
    lines += ["\\bottomrule", "\\end{tabular}"]
    open(os.path.join(a.out, "heatmap.tex"), "w").write("\n".join(lines) + "\n")

    # ----------------------------------------------------------------- headline failures
    def verified(L, c):
        for v in V:
            if v.get("library") != L["name"] or v.get("dist") != c["dist"] or v.get("fn") != c["fn"]:
                continue
            vp = v.get("params") or []
            if len(vp) != len(c["params"]) or not all(floats_eq(p, q) for p, q in zip(vp, c["params"])):
                continue
            if not floats_eq(v.get("x"), c["x"]):
                continue
            return v.get("verdict")
        # round 2 (runners/<key>/verification.json) records case ids directly
        import glob as _g
        f = os.path.join(ROOT, "runners", L["key"], "verification.json")
        if os.path.exists(f):
            d = json.load(open(f))
            for v in (d["items"] if isinstance(d, dict) else d):
                if v.get("id") == c["id"]:
                    return v.get("verdict")
        return None

    picked = []
    for L in libs:
        seen = set()
        for r in D["failures"].get(L["key"], []):
            if r["tier"] != "core":
                continue
            c = byid[r["id"]]
            g = f"{c['dist']}.{c['fn']}"
            if g in seen:
                continue
            seen.add(g)
            picked.append((L, c, r))
            if len(seen) >= a.per_lib:
                break
    M_fail = len(picked)
    lines = ["% Generated by paper/make_tables.py -- do not edit by hand.",
             "\\begin{tabular}{lllll}", "\\toprule",
             "Library & Case & Returned & True value & Ver. \\\\", "\\midrule"]
    for L, c, r in picked:
        vd = verified(L, c)
        mark = {"CONFIRMED": "$\\checkmark$", "DOCUMENTED-LIMITATION": "doc."}.get(vd, "")
        g = f"{c['dist']}.{c['fn']}"
        name = tex_escape(L["name"])
        if g in L.get("notes", {}):
            name += note_mark(L["notes"][g])
        refv = c["ref"]
        reftex = f"1-{sci(1 - refv, 3)}" if 0.999 < refv < 1 else sci(refv, 4)
        lines.append(f"{name} & {call_tex(c)} & {got_tex(r['got'])} & ${reftex}$ & {mark} \\\\")
    lines += ["\\bottomrule", "\\end{tabular}"]
    open(os.path.join(a.out, "failures.tex"), "w").write("\n".join(lines) + "\n")
    with open(os.path.join(a.out, "macros.tex"), "a") as f:
        f.write(f"\\newcommand{{\\NHeadlineRows}}{{{M_fail}}}\n")
        f.write(f"\\newcommand{{\\HeadlinePerLib}}{{{a.per_lib}}}\n")

    # ----------------------------------------------------------------- library list
    lines = ["% Generated by paper/make_tables.py -- do not edit by hand.", "\\begin{itemize}"]
    for lang in langs:
        ls = [L for L in libs if L["lang"] == lang]
        lines.append("\\item \\textbf{" + tex_escape(lang) + "}: " + "; ".join(
            tex_escape(L["name"]) + (" " + tex_escape(L["version"]) if L["version"] else "") for L in ls) + ".")
    lines.append("\\end{itemize}")
    open(os.path.join(a.out, "libraries.tex"), "w").write("\n".join(lines) + "\n")

    print(f"wrote {len(M) + 2} macros, {len(libs)} libraries, {M_fail} headline rows -> {a.out}")


if __name__ == "__main__":
    main()
