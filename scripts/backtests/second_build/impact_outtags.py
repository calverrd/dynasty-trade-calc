"""What the leftover Out tags cost this week, and what one possible rule would give back. Nothing on the site was changed.
The rule looked at: count the tag only when Sleeper's own return date for him (injury_return_date in the projection feed) is after this week's game. Nobody has tested it on past weeks: the feed isn't kept with its tags.
usage: python3 impact_outtags.py"""
from common import *
import ss1_proj as S1
if __name__ == "__main__":
    R = dict(S1.BASE); T = collections.Counter(); L = []
    for s, x in S1.FEED.items():
        p = x["player"]; tag = p.get("injury_status"); back = (p.get("metadata") or {}).get("injury_return_date"); day = x.get("date"); sl = x["stats"].get("pts_ppr") or 0
        if tag not in OUTS or p["position"] not in ("QB", "RB", "WR", "TE"): continue
        due = bool(back) and bool(day) and back <= day; T[("Sleeper still projects him" if sl > 0 else "no projection from Sleeper", "due back by this week's game" if due else "due back later" if back else "no date")] += 1
        if sl > 0 and due: L.append((fix(S1.shown(s, R, tags=False)[0] or 0), f"{p['first_name']} {p['last_name']}", p["position"], x["team"], tag, back, day, fix(sl)))
    print("   QB / RB / WR / TE with an Out, Doubtful, IR, PUP or suspended tag on Tuesday evening, Dec 22:")
    for k, n in sorted(T.items(), key=lambda q: -q[1]): print(f"      {n:4d}  {k[0]}, {k[1]}")
    print(f"   the {len(L)} he'd give back, full PPR (Proj now, Proj with the tag set aside, Sleeper):")
    for v, n, po, t, tag, back, day, sl in sorted(L, reverse=True): print(f"      {n:22s} {po} {t:4s} {tag:4s} due {back}, plays {day}:  0.0 -> {v:4.1f}   (Sleeper {sl:.1f})")
