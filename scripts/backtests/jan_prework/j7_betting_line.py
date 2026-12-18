#!/usr/bin/env python3
"""J7 (staged Dec 18 2026): the betting-line step ("tdg", scorecard.py's top_down_blend_test) against the live blend,
graded live since Week 13. Reads data/proj-scorecard.json only; report plus the filed rule.

Rule (NOTES J7): move tdg into the live blend for next season if it misses less (ALL-position MAE, blend_tdg below
blend) in at least 4 of Weeks 13-17 and start / sit isn't worse (the pooled start / sit score, each position's ss
weighted by its pairs ss_n, over the same weeks: tdg not below blend); else it stays a scorecard line.
N1 cutover (Dec 18): Weeks 13-15 were graded on the 2020-trained projection, 16-17 on the 2013-trained one. Both
sides use our projection, so the switch moves both; the two stretches are printed apart, and if they disagree on the
MAE call the verdict says so for the owner to weigh.
tdgm (the ratio-of-totals k) is reported beside it, not graded (the rule names tdg).
usage: python3 -I j7_betting_line.py REPO OUT_FILE [--season 2026]
"""
import argparse, json, os

WEEKS = range(13, 18); SPLIT = 16; NEED = 4


def week_rows(card, season):
    out = []
    for w in WEEKS:
        e = (card.get("weeks") or {}).get(f"{season}-{w}") or {}
        t = e.get("top_down_blend_test") or {}
        f = t.get("final") or {}
        if e.get("status") != "graded" or "ALL" not in f:
            out.append(dict(week=w, status=e.get("status", "missing"))); continue
        A = f["ALL"]; ss = {}
        for k in ("blend", "blend_tdg", "blend_tdgm"):
            num = sum(f[p][k]["ss"] * f[p][k]["ss_n"] for p in ("QB", "RB", "WR", "TE") if p in f and k in f[p] and f[p][k].get("ss") is not None)
            den = sum(f[p][k]["ss_n"] for p in ("QB", "RB", "WR", "TE") if p in f and k in f[p] and f[p][k].get("ss") is not None)
            ss[k] = (num, den)
        out.append(dict(week=w, status="graded", n=A["n"], blend=A["blend"]["mae"], tdg=A["blend_tdg"]["mae"], tdgm=A["blend_tdgm"]["mae"], ss=ss))
    return out


def verdict(rows):
    G = [r for r in rows if r["status"] == "graded"]
    won = sum(r["tdg"] < r["blend"] for r in G)
    pool = lambda k: (sum(r["ss"][k][0] for r in G) / max(sum(r["ss"][k][1] for r in G), 1))
    ss_b, ss_t = pool("blend"), pool("blend_tdg")
    early = [r for r in G if r["week"] < SPLIT]; late = [r for r in G if r["week"] >= SPLIT]
    half = lambda R: (sum(r["tdg"] < r["blend"] for r in R), len(R))
    ok = len(G) == len(WEEKS) and won >= NEED and ss_t >= ss_b
    e, l = half(early), half(late)
    disagree = bool(e[1] and l[1]) and ((e[0] * 2 > e[1]) != (l[0] * 2 > l[1]))
    return dict(graded=len(G), won=won, ss_blend=ss_b, ss_tdg=ss_t, ok=ok, early=e, late=l, disagree=disagree)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("repo"); ap.add_argument("out"); ap.add_argument("--season", type=int, default=2026)
    a = ap.parse_args()
    card = json.load(open(os.path.join(a.repo, "data", "proj-scorecard.json")))
    R = week_rows(card, a.season); V = verdict(R)
    L = [f"# J7 betting-line step (tdg) vs the live blend, {a.season} Weeks 13-17 (data/proj-scorecard.json)"]
    for r in R:
        if r["status"] != "graded":
            L.append(f"Week {r['week']}: {r['status']}"); continue
        L.append(f"Week {r['week']} ({'2020-trained' if r['week'] < SPLIT else '2013-trained'}): n {r['n']}, MAE blend {r['blend']:.3f}, tdg {r['tdg']:.3f} "
                 f"({r['tdg'] - r['blend']:+.3f}), tdgm {r['tdgm']:.3f}")
    L.append(f"tdg misses less in {V['won']} of {V['graded']} graded weeks (need {NEED} of {len(WEEKS)}); start / sit pooled: blend {V['ss_blend']:.3f}, tdg {V['ss_tdg']:.3f}")
    L.append(f"Weeks 13-15: tdg better in {V['early'][0]} of {V['early'][1]}; Weeks 16-17: {V['late'][0]} of {V['late'][1]}"
             + ("  ** the two stretches disagree: the owner weighs the cutover **" if V["disagree"] else ""))
    L.append("verdict: " + ("not every week graded yet" if V["graded"] < len(WEEKS) else ("MOVE tdg into next season's live blend" if V["ok"] else "tdg stays a scorecard line")))
    open(a.out, "w").write("\n".join(L) + "\n"); print("\n".join(L))


if __name__ == "__main__":
    main()
