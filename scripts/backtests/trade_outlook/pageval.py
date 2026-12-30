"""The page's evalValues and age2y (index.html) in Python, for grading what the sides of a trade are worth later. check_pageval.py holds it to the page's own answers."""
D, A, C = 0.09356, 0.27519, 0.07029      # KTC_ADJ (NUMBERS.md N78)


def raw(p, t, v): return p * (D + A * (p / t) ** 1.3 + C * (p / (v + 2000)) ** 1.28) if p > 0 else 0.


def edge(a, b, top, k=1.):
    """what side a got against side b, in % of the bigger side, best man's bonus in: + = a got more. top: the best man of all"""
    a, b = [x for x in a if x > 0], [x for x in b if x > 0]; ra, rb = sum(a), sum(b); va = vb = 0.
    if a and b and k > 0:
        t = max(*a, *b) if len(a) + len(b) > 1 else a[0]; v = max(top, t); qa, qb = sum(raw(p, t, v) for p in a), sum(raw(p, t, v) for p in b); diff = abs(qa - qb); x = 0.
        if diff > .5:
            lo, hi = 0., 2 * v; j = 0
            while j < 20 and raw(hi, max(t, hi), max(v, hi)) < diff: hi *= 2; j += 1
            for _ in range(40):      # the page halves 60 times; 40 are already far under a thousandth of a point
                m = (lo + hi) / 2
                if raw(m, max(t, m), max(v, m)) < diff: lo = m
                else: hi = m
            x = lo
        sa = max(a) >= max(b); rs, ro, ws, wo = (qa, qb, ra, rb) if sa else (qb, qa, rb, ra); s = wo - ws + (x if rs >= ro else -x); star, other = max(0., s) * k, max(0., -s) * k; va, vb = (star, other) if sa else (other, star)
    ea, eb = ra + va, rb + vb; return (ea - eb) / max(ea, eb, 1) * 100
