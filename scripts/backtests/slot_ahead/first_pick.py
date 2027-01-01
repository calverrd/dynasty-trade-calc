#!/usr/bin/env python3
"""A correction to J146 and J149 (Fable's check 31, Jan 1 2027), not a new form: lab.py called the truth "the page's own rule", but once the order is final the page prices the 1.01 at 1.30 times KTC's Early first
(FIRST_PICK, N211), not on the line. The same two prices against that truth, and a plain pull toward the middle beside them. usage: python3 first_pick.py SLOTS.jsonl[,...]      (prints; nothing is picked from it)"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); from stamp import stamp; import importlib.util
_s = importlib.util.spec_from_file_location("slot_lab", os.path.join(HERE, "lab.py")); L = importlib.util.module_from_spec(_s); _s.loader.exec_module(L)
KTC = json.load(open(os.path.join(HERE, "..", "..", "..", "tests", "site", "fixtures", "prices-2026-12-24", "ktc.json")))["players"]; KTC = KTC.values() if isinstance(KTC, dict) else KTC      # the prices slots.mjs reads
EARLY, FIRST = next(p["superflexValues"]["value"] for p in KTC if p["playerName"] == "2027 Early 1st"), 1.30      # FIRST: the page's FIRST_PICK


def main(f):
    D = L.load(f); top = D.T1[D.fin == 1].max(); last = D.fin == 1; print(f"{D.lg.nunique()} leagues, {len(D)} team-weeks; the 1.01 on the line {top:,.0f}, the page's final price {EARLY * FIRST:,.0f}; {100 * last.mean():.1f}% of rows finish there")
    E = D.assign(T1=D.T1.where(~last, EARLY * FIRST))
    for nm, (a, b) in L.LOOKS.items():
        d = D[D.k.between(a, b)].assign(H1=lambda x: (x.S1 + x.F1) / 2); e = E[E.k.between(a, b)].assign(H1=lambda x: (x.S1 + x.F1) / 2); o = L.look(e)
        print(f"{nm}: as filed, today {L.rms(d, 'S'):.0f}, half way to the middle {L.rms(d, 'H'):.0f}, played out {L.rms(d, 'A'):.0f}; the 1.01 at its final price, today {L.rms(e, 'S'):.0f}, half way {L.rms(e, 'H'):.0f}, played out {L.rms(e, 'A'):.0f} ({100 * (1 - L.rms(e, 'A') / L.rms(e, 'S')):.1f}% closer)")
        print(f"  played out against today {o['g'][0]:+,.0f} [{o['g'][1]:+,.0f}, {o['g'][2]:+,.0f}]; by season " + " ".join(f"{k} {v:+,.0f}" for k, v in o["s"].items()) + f"; weeks better {int((o['k'] < 0).sum())} of {len(o['k'])}; rules {[bool(x) for x in o['rules']]}")
        q = e[e.fin == 1]; print(f"  teams that do finish last ({len(q)} rows): priced {q.S1.mean():,.0f} today, {q.A1.mean():,.0f} played out, worth {q.T1.mean():,.0f}")


if __name__ == "__main__":
    if len(sys.argv) != 2: sys.exit(__doc__)
    print(stamp(__file__)); main(sys.argv[1])
