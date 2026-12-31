"""J100 parts 2 and 3: the Weekly Report's own play-by-play section, run on past seasons. The lines are cut out of the live build_report.py (common.LIVE) and executed; nothing is retyped.

week_block(y, W, who) -> what the builder writes for a report that recaps week W: "teams" (its rows) and "ez" (every man, not only the first 15; the page's 15 are the first 15 rows).
who = {player id: position}. The builder writes names; here the id stands in for the name. python3 report_block.py builds the small play files once."""
import json
import math
import os
import re
import subprocess
import sys
import textwrap

import pandas as pd

from common import FIX, RAW, SEASONS, TMP, live

USE = ["season_type", "week", "posteam", "play_type", "pass_oe", "yardline_100", "air_yards", "rusher_player_id", "receiver_player_id", "qb_kneel", "qb_scramble", "two_point_attempt"]


def _code():
    s = live("scripts/report/build_report.py")
    a, b = s.index("            use = ["), s.index('            out["teams"] = tr\n')
    c = textwrap.dedent(s[a:b] + '            out["teams"] = tr\n')
    assert json.loads(re.search(r"use = (\[.*?\])", c).group(1)) == USE
    n = c.replace('out["ez"] = board(ta, "receiver_player_id", 15)', 'out["ez"] = board(ta, "receiver_player_id", 10 ** 6)')     # every man; order unchanged
    assert n != c
    return compile(n, "build_report.py", "exec"), re.search(r"r1 = lambda.*|def r1\(.*(?:\n    .*)*", s).group(0)


CODE, R1 = _code()


def small(y):
    f = f"{TMP}/pbp_{y}.csv"
    if not os.path.exists(f):
        d = pd.read_csv(f"{RAW}/pbp/pbp_{y}.csv.gz", usecols=USE, low_memory=False)
        d = d[(d.season_type == "REG") & d.play_type.isin(["run", "pass"])]; d["posteam"] = d.posteam.replace(FIX)
        d.to_csv(f + ".tmp", index=False); os.replace(f + ".tmp", f)
    return f


def week_block(y, W, who):
    ns = dict(pbp=small(y), W=W, P={i: dict(pos=p, n=i) for i, p in who.items()}, out={}, pd=pd, math=math)
    exec(R1, ns); exec(CODE, ns)
    return ns["out"]


def page_lists(teams_by_key):
    """report.html's own teams(): {key: rows} -> {key: {list title: [teams]}}"""
    js = live("report.html"); a = js.index("    function teams() {"); b = js.index("    function how() {")
    src = """const IN=JSON.parse(require('fs').readFileSync(0,'utf8'));let ED={};const esc=x=>x,TM=x=>x,sg=x=>String(x),f1=x=>String(x);
""" + js[a:b] + """
const O={};for(const k in IN){ED={teams:IN[k]};const h=teams();O[k]={};h.split('<h3 class="sm">').slice(1).forEach(p=>{O[k][p.split('</h3>')[0]]=[...p.matchAll(/<span class="n">([^<]*)<\\/span>/g)].map(m=>m[1])})}
process.stdout.write(JSON.stringify(O));"""
    r = subprocess.run(["node", "-e", src], input=json.dumps(teams_by_key), capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-500:]
    return json.loads(r.stdout)


if __name__ == "__main__":
    for y in SEASONS:
        print(y, small(y), os.path.getsize(small(y)) // 1024, "KB"); sys.stdout.flush()
