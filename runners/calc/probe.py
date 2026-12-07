"""Diagnose formula syntax: write variants, compute with soffice, print results + LO's own re-saved formulas."""
import os, subprocess, sys, tempfile, csv, re
V = ["of:=GAMMA(0.5)", "of:=GAMMA(1E-10)", "of:=GAMMA(1e-10)", "of:=1+1",
     "of:=COM.MICROSOFT.NORM.DIST(0;0;1;1)", "of:=NORM.DIST(0;0;1;1)", "of:=NORMDIST(0;0;1;1)",
     "of:=COM.MICROSOFT.T.DIST(-2;3;1)", "of:=COM.MICROSOFT.ERF.PRECISE(0.5)", "of:=ERF(0.5)",
     "of:=COM.MICROSOFT.GAMMALN.PRECISE(0.5)", "of:=GAMMALN(0.5)", "of:=COM.MICROSOFT.CHISQ.DIST.RT(3;2)"]
cells = "\n".join(f'<table:table-row><table:table-cell office:value-type="string"><text:p>{i}</text:p></table:table-cell>'
                  f'<table:table-cell table:formula="{f}"/></table:table-row>' for i, f in enumerate(V))
fods = f'''<?xml version="1.0" encoding="UTF-8"?>
<office:document xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0" xmlns:of="urn:oasis:names:tc:opendocument:xmlns:of:1.2" xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0" office:version="1.3" office:mimetype="application/vnd.oasis.opendocument.spreadsheet">
<office:body><office:spreadsheet><table:table table:name="t">{cells}</table:table></office:spreadsheet></office:body></office:document>'''
td = tempfile.mkdtemp(); src = os.path.join(td, "p.fods"); open(src, "w").write(fods)
prof = "file://" + os.path.join(td, "profile")
for fmt in ["csv", "fods"]:
    od = os.path.join(td, fmt); os.makedirs(od)
    r = subprocess.run(["soffice", f"-env:UserInstallation={prof}", "--headless", "--convert-to", fmt, "--outdir", od, src], capture_output=True, text=True)
    print(r.stdout, r.stderr)
print(open(os.path.join(td, "csv", "p.csv")).read())
x = open(os.path.join(td, "fods", "p.fods")).read()
for m in re.finditer(r'table:formula="([^"]*)"[^>]*?(office:value="[^"]*")?', x): print(m.group(1), m.group(2))
