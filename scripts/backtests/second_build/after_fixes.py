"""The second build against the page with the four fixes in it (branch fixes-second-build): the same checks as before, with my own version of the new tag rule in place of "Out = 0".
The rule, from its description (NUMBERS N192), not from the page's code: a tag (Out, Doubtful, IR, PUP, Sus) is left over from last week when Sleeper's return date is on or before the game and Sleeper still projects
points for him. Out and Doubtful count again from the day his team's final injury report is due: two calendar days before the game, one for a game on a Wednesday, Thursday or Friday.
usage: SB_PRIV=<a copy of the captures, read off the fixed page> python3 after_fixes.py proj | lineups | kdst | win        (the frozen Sleeper answers and AS_OF, the day the page was read, decide which tags are old)"""
import datetime, json, os, re, runpy, sys
import common
AS_OF = datetime.date.fromisoformat(os.environ.get("AS_OF", "2026-12-22")); seen = {}


def old_tag(x):
    p = x.get("player") or {}; tag, back, day = p.get("injury_status"), (p.get("metadata") or {}).get("injury_return_date"), x.get("date")
    if tag not in common.OUTS or not back or not day or not float((x.get("stats") or {}).get("pts_ppr") or 0) > 0: return False
    game = datetime.date.fromisoformat(day); final = game - datetime.timedelta(days=1 if game.strftime("%a") in ("Wed", "Thu", "Fri") else 2)
    return datetime.date.fromisoformat(back) <= game and (tag not in ("Out", "Doubtful") or AS_OF < final)


def clean(d):
    if isinstance(d, list):
        for x in d:
            if isinstance(x, dict) and "taxi" in x and "players" in x: off = set(x.get("reserve") or []) | set(x.get("taxi") or []); x["players"] = [p for p in x["players"] or [] if p not in off]      # nobody in an IR or taxi slot can start
            if isinstance(x, dict) and "player" in x and old_tag(x): seen[str(x["player_id"])] = f"{x['player']['first_name']} {x['player']['last_name']} ({x['player']['injury_status']})"; x["player"]["injury_status"] = None
    return d


for name in ("page_sleeper", "sleeper", "page_feed"):
    f = getattr(common, name)
    def wrap(*a, f=f, **k):
        r = f(*a, **k); return {u: clean(d) for u, d in r.items()} if isinstance(r, dict) else clean(r)
    setattr(common, name, wrap)
strip = lambda t: re.sub(r" · (?:was (?:Out|Doubtful)|due off \w+|due back)(?=[,\n]|$)| \((?:was (?:Out|Doubtful)|due off \w+|due back)\)|(?<=\w) (?:was (?:Out|Doubtful)|due off \w+|due back)$", "", t, flags=re.M)
priv0 = common.priv
def priv(path):
    d = priv0(path)
    if path.startswith("cap/match_"): return {k: strip(v) if isinstance(v, str) else v for k, v in d.items()}
    if path.startswith("cap/proj_"): [r.update(txt=strip(r["txt"])) for t in ("ALL", "K") for r in d[t]]
    return d
common.priv = priv
import ss4_kdst as S4                                                                          # fourth-down stops in the season file's rows, for a league that pays for them (the page has them now)
box0 = S4.filebox
def filebox(R):
    o = box0(R); d = common.site(f"data/stats/{common.NOW}.json")["def"]
    for r in d["rows"]: r = dict(zip(d["cols"], r)); o[common.tm(r["tm"])][r["w"]] += R.get("def_4_and_stop", 0) * r["stop4"]
    return o
S4.filebox = filebox
if __name__ == "__main__":
    if sys.argv[1] == "kdst": src = open("ss4_kdst.py", encoding="utf-8").read(); i = src.index("def filebox(R):"); j = src.index("def box(R, what):"); g = {"__name__": "__main__", "filebox": filebox}; exec(compile(src[:i] + src[j:], "ss4_kdst.py", "exec"), g)
    else: runpy.run_path({"proj": "ss1_proj.py", "lineups": "ss3_lineups.py", "win": "ss7_win.py"}[sys.argv[1]], run_name="__main__")
    print(f"   old tags set aside by my rule: {len(seen)}:", ", ".join(seen.values()))
