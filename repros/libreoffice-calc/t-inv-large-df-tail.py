# LibreOffice Calc: =T.INV(1e-30;100000) returns -50000 (true -11.4678). Run: python3 t-inv-large-df-tail.py
from calc_eval import report
TRUE_VALUE = -11.467821021161701  # mpmath, 60 digits (see ../truth.py)
report("=T.INV(1E-30;100000)", "COM.MICROSOFT.T.INV(1E-30;100000)", TRUE_VALUE)
