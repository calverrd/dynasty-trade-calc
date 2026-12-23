"""G (PLAN.md), report only: kdst_v2's one-at-a-time screen (explore.py section 2: its inputs, its base sets, its own screen()) on 2018-2025 beside 2002-2017. explore.py's set-up is run from
its file up to its first results section, so the inputs here are its inputs. Nothing ships from this. usage: RAW_DIR=... LAB_DIR=... python3 screen2018.py > out/g.txt"""
import contextlib, io, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(HERE, "..", "kdst_v2", "explore.py")).read(); cut = src.index("print('## 1. Kicker input sets"); g = {"__name__": "explore_setup"}; exec(compile(src[:cut], "explore.py", "exec"), g)
d, rat, screen = g["d"], g["rat"], g["screen"]


def run(win):
    g["yrs"] = win; buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        base = ['imp', 'spread', 'dome', 'O_kpts', 'D_kpts']; screen(d, 'kpts', ['imp'], ['spread', 'total', 'home', 'dome', 'ret'], 'K1')
        screen(d, 'kpts', base, ['home', 'total', 'ret', 'wp', 'owp', 'movsd', 'omovsd', 'lastmov', 'olastmov', 'imp2', 'sp2', 'asp', 'fav', 'turf', 'cold', 'div', 'mnf', 'tnf', 'rd', 'late', 'cw', 'cwl', 'acc', 'newk', 'goXimp', 'neutral'] + [c for c in rat if c not in base], 'K2')
        e = d.copy(); e['dsp'] = -e.spread; e['dh'] = 1 - e.home; base = ['imp', 'dsp', 'O_dpts', 'D_dpts']; e = e[e.dpts.notna()]
        screen(e, 'dpts', ['imp'], ['dsp', 'total', 'dh', 'dome', 'ret'], 'D1'); screen(e, 'dpts', base, ['dh', 'total', 'dome', 'ret', 'wp', 'owp', 'movsd', 'omovsd', 'lastmov', 'olastmov', 'imp2', 'sp2', 'asp', 'turf', 'cold', 'div', 'mnf', 'tnf', 'rd', 'late', 'cw', 'cwl', 'neutral'] + [c for c in rat if c not in base], 'D2')
    out = {}; lab = None
    for ln in buf.getvalue().splitlines():
        m = re.match(r"^(K1|K2|D1|D2) \|", ln)
        if m: lab = m.group(1); continue
        for nm, b, t in re.findall(r"(\S+) ([+-]\d+\.\d+) \(t ([+-]\d+\.\d+)\)", ln): out[(lab, nm)] = (float(b), float(t))
    return out


old, new = run((2002, 2017)), run((2018, 2025)); n = {w: int(d.season.between(*w).sum()) for w in ((2002, 2017), (2018, 2025))}
print(f"# G. kdst_v2's one-at-a-time screen on 2018-2025 beside 2002-2017 (report only). Standardized weight and t (week clusters) of each input added alone to the base set. Rows: 2002-2017 {n[(2002, 2017)]}, 2018-2025 {n[(2018, 2025)]} team-weeks (Weeks 3+)")
names = {"K1": "KICKERS, added to [implied total]", "K2": "KICKERS, added to [implied total, spread, dome, own and opponent kicking ratings]", "D1": "D/ST, added to [opponent implied total]", "D2": "D/ST, added to [opponent implied, spread, own and opponent D/ST ratings]"}
flag = []
for lab in ("K1", "K2", "D1", "D2"):
    ks = sorted([k for k in new if k[0] == lab], key=lambda k: -abs(new[k][1])); print(f"\n{names[lab]}: {len(ks)} inputs\n  {'input':10s} {'2018-2025':>16s} {'2002-2017':>16s}")
    for k in ks:
        b1, t1 = new[k]; b0, t0 = old.get(k, (float('nan'), float('nan'))); mark = ""
        if abs(t1) >= 3.5: mark = "  <- 3.5+, same sign before" if t0 * t1 > 0 else "  <- 3.5+, sign differs from 2002-2017"; flag.append((lab, k[1], t1, t0))
        if abs(t1) >= 2 or abs(t0) >= 3: print(f"  {k[1]:10s} {b1:+.2f} (t {t1:+.1f})   {b0:+.2f} (t {t0:+.1f}){mark}")
    print(f"  (the other {sum(1 for k in ks if not (abs(new[k][1]) >= 2 or abs(old.get(k, (0, 0))[1]) >= 3))} are under |t| 2 on 2018-2025 and under 3 on 2002-2017)")
print("\nAt |t| 3.5 or more on 2018-2025: " + ("; ".join(f"{a} {b} (t {c:+.1f}; 2002-2017 t {e:+.1f})" for a, b, c, e in flag) if flag else "none"))
