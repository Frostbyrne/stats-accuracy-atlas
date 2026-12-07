"""LibreOffice Calc runner.

Usage: run.py cases.json out.json [soffice]

Writes one formula per case into a flat-ODS spreadsheet, lets LibreOffice compute it headlessly,
exports CSV with 17 significant digits, and maps the values back to case ids.

Fairness rules (spreadsheet conventions):
- t, chi2 and F use integer degrees of freedom only: spreadsheet functions (Excel and, for
  compatibility, Calc) may truncate non-integer df, so those cases are skipped, not scored.
- Only native functions; no special function is synthesized from a distribution.
"""
import csv
import re
import json
import os
import subprocess
import sys
import tempfile
from xml.sax.saxutils import escape


def num(v):
    return "%.17g" % float(v)


def formula(c):
    p, x, fn, d = c["params"], c["x"], c["fn"], c["dist"]
    isint = lambda v: float(v) == int(float(v))
    if d == "special":
        a = num(p[0])
        return {"lgamma": f"GAMMALN.PRECISE({a})", "gamma": f"GAMMA({a})",
                "erf": f"ERF.PRECISE({a})", "erfc": f"ERFC.PRECISE({a})"}.get(fn)
    X = num(x) if x is not None else None
    if d == "normal":
        mu, s = num(p[0]), num(p[1])
        return {"cdf": f"NORM.DIST({X};{mu};{s};1)", "pdf": f"NORM.DIST({X};{mu};{s};0)",
                "ppf": f"NORM.INV({X};{mu};{s})"}.get(fn)
    if d == "t":
        if not isint(p[0]):
            return None
        n = num(p[0])
        return {"cdf": f"T.DIST({X};{n};1)", "pdf": f"T.DIST({X};{n};0)", "sf": f"T.DIST.RT({X};{n})",
                "ppf": f"T.INV({X};{n})"}.get(fn)
    if d == "chi2":
        if not isint(p[0]):
            return None
        k = num(p[0])
        return {"cdf": f"CHISQ.DIST({X};{k};1)", "pdf": f"CHISQ.DIST({X};{k};0)",
                "sf": f"CHISQ.DIST.RT({X};{k})", "ppf": f"CHISQ.INV({X};{k})"}.get(fn)
    if d == "gamma":
        a, th = num(p[0]), num(p[1])
        return {"cdf": f"GAMMA.DIST({X};{a};{th};1)", "pdf": f"GAMMA.DIST({X};{a};{th};0)",
                "ppf": f"GAMMA.INV({X};{a};{th})"}.get(fn)
    if d == "f":
        if not (isint(p[0]) and isint(p[1])):
            return None
        d1, d2 = num(p[0]), num(p[1])
        return {"cdf": f"F.DIST({X};{d1};{d2};1)", "pdf": f"F.DIST({X};{d1};{d2};0)",
                "sf": f"F.DIST.RT({X};{d1};{d2})", "ppf": f"F.INV({X};{d1};{d2})"}.get(fn)
    if d == "beta":
        a, b = num(p[0]), num(p[1])
        return {"cdf": f"BETA.DIST({X};{a};{b};1)", "pdf": f"BETA.DIST({X};{a};{b};0)",
                "ppf": f"BETA.INV({X};{a};{b})"}.get(fn)
    if d == "binomial":
        n, pr = num(p[0]), num(p[1])
        return {"cdf": f"BINOM.DIST({X};{n};{pr};1)", "pdf": f"BINOM.DIST({X};{n};{pr};0)"}.get(fn)
    if d == "poisson":
        lam = num(p[0])
        return {"cdf": f"POISSON.DIST({X};{lam};1)", "pdf": f"POISSON.DIST({X};{lam};0)"}.get(fn)
    return None


ODF_NATIVE = {"GAMMA"}  # OpenFormula names; Excel-2010 functions are stored as COM.MICROSOFT.<NAME> in ODF


def to_odf(f):
    return re.sub(r"\b([A-Z][A-Z0-9.]*)\(",
                  lambda m: (m.group(1) if m.group(1) in ODF_NATIVE else "COM.MICROSOFT." + m.group(1)) + "(", f)


def main():
    cases = json.load(open(sys.argv[1]))
    out_path = sys.argv[2]
    soffice = sys.argv[3] if len(sys.argv) > 3 else "soffice"
    rows = [(c["id"], to_odf(f)) for c in cases for f in [formula(c)] if f]
    cells = "\n".join(
        f'<table:table-row><table:table-cell office:value-type="float" office:value="{i}"/>'
        f'<table:table-cell table:style-name="ce1" table:formula="of:={escape(f, {chr(34): "&quot;"})}"/></table:table-row>'
        for i, f in rows)
    fods = f'''<?xml version="1.0" encoding="UTF-8"?>
<office:document xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0"
 xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0" xmlns:of="urn:oasis:names:tc:opendocument:xmlns:of:1.2"
 xmlns:style="urn:oasis:names:tc:opendocument:xmlns:style:1.0"
 xmlns:number="urn:oasis:names:tc:opendocument:xmlns:datastyle:1.0"
 office:version="1.3" office:mimetype="application/vnd.oasis.opendocument.spreadsheet">
<office:automatic-styles>
 <number:number-style style:name="N1"><number:scientific-number number:decimal-places="16" number:min-integer-digits="1" number:min-exponent-digits="2"/></number:number-style>
 <style:style style:name="ce1" style:family="table-cell" style:data-style-name="N1"/>
</office:automatic-styles>
<office:body><office:spreadsheet><table:table table:name="cases">
{cells}
</table:table></office:spreadsheet></office:body></office:document>'''
    with tempfile.TemporaryDirectory() as td:
        src = os.path.join(td, "cases.fods")
        open(src, "w").write(fods)
        prof = "file://" + os.path.join(td, "profile")
        # Re-save as flat ODS: LibreOffice stores each computed value at full (round-trip) precision
        # in office:value, whereas its CSV writer rounds to 15 significant digits.
        outdir = os.path.join(td, "out")
        os.makedirs(outdir)
        subprocess.run([soffice, f"-env:UserInstallation={prof}", "--headless", "--calc", "--convert-to", "fods",
                        "--outdir", outdir, src], check=True, capture_output=True, timeout=1800)
        import xml.etree.ElementTree as ET
        NS = {"office": "urn:oasis:names:tc:opendocument:xmlns:office:1.0",
              "table": "urn:oasis:names:tc:opendocument:xmlns:table:1.0",
              "text": "urn:oasis:names:tc:opendocument:xmlns:text:1.0"}
        O = "{%s}" % NS["office"]
        root = ET.parse(os.path.join(outdir, "cases.fods")).getroot()
        out = {}
        for row in root.iter("{%s}table-row" % NS["table"]):
            cells = row.findall("table:table-cell", NS)
            if len(cells) < 2 or cells[0].get(O + "value") is None:
                continue
            cid = str(int(float(cells[0].get(O + "value"))))
            c = cells[1]
            v = c.get(O + "value")
            if v is not None and c.get(O + "value-type") == "float":
                f = float(v)
                out[cid] = f if f == f and abs(f) != float("inf") else str(f)
            else:
                txt = "".join(c.itertext()).strip()
                out[cid] = "ERR:" + (txt or "no value")
    json.dump(out, open(out_path, "w"))
    print(f"{len(rows)} formulas, {len(out)} results")


if __name__ == "__main__":
    main()
