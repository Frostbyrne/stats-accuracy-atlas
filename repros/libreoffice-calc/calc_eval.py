"""Evaluate one spreadsheet formula with headless LibreOffice Calc; return (value, version)."""
import os, re, subprocess, tempfile
import xml.etree.ElementTree as ET


def calc_eval(odf_formula):
    fods = ('<?xml version="1.0" encoding="UTF-8"?><office:document '
            'xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
            'xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0" '
            'xmlns:of="urn:oasis:names:tc:opendocument:xmlns:of:1.2" office:version="1.3" '
            'office:mimetype="application/vnd.oasis.opendocument.spreadsheet"><office:body><office:spreadsheet>'
            '<table:table table:name="t"><table:table-row>'
            f'<table:table-cell table:formula="of:={odf_formula}"/>'
            '</table:table-row></table:table></office:spreadsheet></office:body></office:document>')
    with tempfile.TemporaryDirectory() as td:
        src = os.path.join(td, "r.fods"); open(src, "w").write(fods)
        out = os.path.join(td, "out"); os.makedirs(out)
        subprocess.run(["soffice", f"-env:UserInstallation=file://{td}/p", "--headless", "--calc",
                        "--convert-to", "fods", "--outdir", out, src], check=True, capture_output=True, timeout=600)
        root = ET.parse(os.path.join(out, "r.fods")).getroot()
        O = "{urn:oasis:names:tc:opendocument:xmlns:office:1.0}"
        cell = next(root.iter("{urn:oasis:names:tc:opendocument:xmlns:table:1.0}table-cell"))
        v = cell.get(O + "value")
        val = float(v) if v is not None else float("nan")
    ver = re.search(r"LibreOffice (\S+)", subprocess.run(["soffice", "--version"], capture_output=True, text=True).stdout)
    return val, (ver.group(1) if ver else "?")


def report(call, odf_formula, true_value, threshold=1e-8):
    got, ver = calc_eval(odf_formula)
    rel = abs(got - true_value) / abs(true_value) if got == got else float("inf")
    bug = not (rel <= threshold)
    print(f"LibreOffice Calc {ver} | {call} | returned: {got:.16e} | true: {true_value:.16e} | "
          f"rel.err: {rel:.3e} | {'PASS-BUG-PRESENT' if bug else 'FAIL-NOT-REPRODUCED'}")
