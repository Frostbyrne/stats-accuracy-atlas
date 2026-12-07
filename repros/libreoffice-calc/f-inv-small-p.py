# LibreOffice Calc: =F.INV(1e-15;1;1) returns 1.11e-16 (true 2.4674e-30). Run: python3 f-inv-small-p.py
from calc_eval import report
TRUE_VALUE = 2.4674011002723400e-30  # mpmath: tan(pi*p/2)^2 for F(1,1) (see ../truth.py)
report("=F.INV(1E-15;1;1)", "COM.MICROSOFT.F.INV(1E-15;1;1)", TRUE_VALUE)
