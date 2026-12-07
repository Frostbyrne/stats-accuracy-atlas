# LibreOffice Calc: =F.DIST(2.46740110027234E-30;1;1;1) returns 0 (true 1e-15). Run: python3 f-dist-small-x.py
from calc_eval import report
TRUE_VALUE = 1.0000000000000001e-15  # mpmath: (2/pi)*atan(sqrt(x)) for F(1,1) (see ../truth.py)
report("=F.DIST(2.46740110027234E-30;1;1;1)", "COM.MICROSOFT.F.DIST(2.46740110027234E-30;1;1;1)", TRUE_VALUE)
