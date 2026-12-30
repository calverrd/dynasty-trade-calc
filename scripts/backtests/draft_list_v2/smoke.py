"""The code runs end to end on shuffled results (worths dealt out at random inside each class), so nothing true is seen before the plan is filed. python smoke.py RAW DRAFTS.json FPECR.parquet"""
import sys

import numpy as np

import relist as Q
_w = Q.J.Lab.worth
def dealt(self, l, H, classes, whole=False):
    z = _w(self, l, H, classes, whole); r = np.random.default_rng(7)
    for c in classes: i = np.flatnonzero(((self.D.yr == c) & z.notna()).values); z.iloc[i] = z.values[r.permutation(i)]
    return z
_t = Q.selftest
def st(L): got = _t(L); Q.J.Lab.worth = dealt; return got
Q.selftest = st; Q.open = lambda f, m="r", *a: open(f, m) if m == "r" else __import__("io").StringIO(); Q.main(*sys.argv[1:])
