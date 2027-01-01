"""Who is an alpha, with exact heights where they matter -> labels.csv (yr, pk, alpha, how, inches, pounds). python3 labels.py   (reads ~/alpha_raw; run once, before the lab)
The lines are the owner's (5'11"+, 195+ lb, BMI 26+). nflverse's combine heights are whole inches, and 5'11" and BMI 26 both turn on eighths.
  exact    the man's own pre-draft table (Combine or pro day) on Wikipedia, CC BY-SA, asked for only where the two below disagree or the sheet has no label
  agree    the owner's Hit Rates sheet (made with exact heights; NOTES, Nov 27) and the whole-inch sizes say the same
  sheet    only the sheet has him (no Combine size)
  inches   only the whole-inch sizes have him"""
import csv, json, os, re, sys
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "alpha_filter")); RAW = os.path.expanduser("~/alpha_raw"); sys.path.insert(0, RAW)
import alpha as A, sizes as Z
nm = lambda s: re.sub(r"[^a-z]", "", re.sub(r"\b(jr|sr|ii|iii|iv|v)\b\.?", "", s.lower()))


def label(whole, sheet, exact):
    """(alpha?, how) from the whole-inch size, the sheet's word and the exact size; any may be missing"""
    w = A.alpha(*whole) if all(whole) else None; s = None if sheet is None else "Alpha" in sheet
    if all(exact): return A.alpha(*exact), "exact"
    if w is not None and s is not None and w == s: return w, "agree"
    if s is not None: return s, "sheet"
    return (w, "inches") if w is not None else (None, "none")


if __name__ == "__main__":
    assert label((74, 201), "Clogger Alpha Runt", (73.625, 201)) == (True, "exact") and label((74, 201), None, (None, None)) == (False, "inches") and label((None, None), "Clogger Beta Runt", (None, None)) == (False, "sheet") and label((73, 215), "Alpha", (None, None)) == (True, "agree") and label((73, 196), "Alpha", (None, None)) == (True, "sheet")
    SH, G, out, odd = json.load(open(f"{RAW}/sheet.json")), json.load(open(f"{RAW}/pages/all.json")), [], []
    for r in A.rows():
        k = f"{r['yr']}-{int(r['pk'])}"; ex = Z.read(G[k][1])[:2] if k in G else (None, None); wh = (r["ht"], r["wt"])
        if all(ex) and all(wh) and (abs(ex[0] - wh[0]) > 1.01 or abs(ex[1] - wh[1]) > 12): odd.append((r["n"], ex, wh)); ex = (None, None)      # a size that can't be the same man's
        a, how = label(wh, SH.get(f"{r['yr']}|{nm(r['n'])}"), ex); out.append((r["yr"], int(r["pk"]), "" if a is None else int(a), how, ex[0] or r["ht"] or "", int(ex[1] or r["wt"] or 0) or ""))
    csv.writer(open(os.path.join(HERE, "labels.csv"), "w"), lineterminator="\n").writerows([("yr", "pk", "alpha", "how", "inches", "pounds")] + out)
    from collections import Counter
    print(len(out), "men;", Counter((h, a) for _, _, a, h, _, _ in out)); print("set aside:", odd); W = {(r["yr"], int(r["pk"])): r for r in A.rows()}
    ch = [(W[y, p]["n"], a, i, w) for y, p, a, h, i, w in out if h in ("exact", "sheet") and W[y, p]["ht"] and a != int(A.alpha(W[y, p]["ht"], W[y, p]["wt"]))]; print(len(ch), "change from the whole-inch label:", ch)
