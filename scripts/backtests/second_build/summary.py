"""Every comparison on one page, read from out/*.json: what was checked, how many, the typical gap (average of the absolute gaps), the biggest and whose, and whether it met its line. usage: python3 summary.py > out/summary.txt"""
import glob, json, os
from common import OUT
if __name__ == "__main__":
    for f in ("ss1_ss2", "ss3", "ss4", "ss5", "ss6", "ss7", "tr8", "tr9", "tr10", "tr11", "tr12"):
        for r in json.load(open(os.path.join(OUT, f + ".json"))):
            big = f"{r['biggest']:.2f} {r['whose']}" if r.get("biggest") else "0"
            print(f"{'PASS' if r['ok'] else 'MISS'} | {r['item']} | {r['what']} | {r['n']} | {r.get('same', '')} same" + (f" | typical {r['mean']:.3f} | biggest {big}" if "mean" in r else ""))
