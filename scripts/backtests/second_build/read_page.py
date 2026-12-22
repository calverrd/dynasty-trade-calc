"""Opens the real page (index.html as main serves it) in Chrome and writes down what it prints. Nothing is taken from its code: every number here is text or a tooltip on the screen.
Every Sleeper answer is kept the first time and handed back the same after that (SB_PRIV/snap), so the page and the second build work from one set of inputs. Two things are changed on the way in, never in the page:
the league's scoring (to see one week in several scorings) and this week's opponents (Sleeper hasn't posted them yet; without them the page has no lineup check and no win chance to read).
usage: python3 read_page.py setup | proj | edge | match | title | chart | sells | rookies [league tags]       (needs a server on SB_URL, Chrome, playwright; SB_TWCSS = a Tailwind sheet, since the CDN may be blocked)"""
import asyncio, hashlib, json, os, re, sys
from playwright.async_api import async_playwright
from common import PRIV, NOW, WEEK, priv
URL = os.environ.get("SB_URL", "http://127.0.0.1:8765/index.html"); CSS = open(os.environ["SB_TWCSS"]).read() if os.environ.get("SB_TWCSS") else ""
SNAP = os.path.join(PRIV, "snap"); CAP = os.path.join(PRIV, "cap"); os.makedirs(SNAP, exist_ok=True); os.makedirs(CAP, exist_ok=True)
IXP = os.path.join(SNAP, "index.json"); IX = json.load(open(IXP)) if os.path.exists(IXP) else {}
LG = priv("leagues.json"); TAGS = [k for k in LG if len(k) == 1]
BASE = {"pass_yd": .04, "pass_td": 4, "pass_int": -1, "pass_2pt": 2, "rush_yd": .1, "rush_td": 6, "rush_2pt": 2, "rec": 1, "rec_yd": .1, "rec_td": 6, "rec_2pt": 2, "fum_lost": -2}      # Sleeper's own default, full PPR
VARIANTS = {"ppr": {}, "half": {"rec": .5}, "tep": {"bonus_rec_te": .5}, "six": {"pass_td": 6}}


class Site:
    """a browser whose Sleeper answers are frozen; patch = {part of an address: function(json) -> json}"""
    def __init__(s, patch=None, ls=None, w=1280): s.patch, s.ls, s.w = patch or {}, ls, w

    async def __aenter__(s):
        s.p = await async_playwright().start()
        s.b = await s.p.chromium.launch(executable_path=os.environ.get("CHROME_PATH", "/usr/bin/google-chrome"), args=["--no-sandbox"], proxy={"server": os.environ["HTTPS_PROXY"], "bypass": "127.0.0.1,localhost"} if os.environ.get("HTTPS_PROXY") else None)
        s.c = await s.b.new_context(viewport={"width": s.w, "height": 1000}, timezone_id="America/Chicago", locale="en-US"); s.errs = []
        await s.c.add_init_script("window.tailwind={config:{}}")
        if s.ls: await s.c.add_init_script("(()=>{const x=" + json.dumps(s.ls) + ";for(const k in x)localStorage.setItem(k,x[k])})()")
        await s.c.route("**://cdn.tailwindcss.com/**", lambda r: r.fulfill(status=200, content_type="text/javascript", body=""))
        await s.c.route("**://fonts.g*/**", lambda r: r.fulfill(status=200, content_type="text/css", body=""))
        await s.c.route(re.compile(r"https://api\.sleeper\.(app|com)/"), s.sleeper)
        s.pg = await s.c.new_page(); s.pg.on("pageerror", lambda e: s.errs.append(str(e)[:200])); return s

    async def __aexit__(s, *a):
        json.dump(IX, open(IXP, "w"), indent=0); await s.b.close(); await s.p.stop()

    async def sleeper(s, route):
        u = route.request.url
        if s.patch.get("no league") and "/v1/league/" in u: await route.abort(); return
        if u not in IX:
            r = await route.fetch(); body = await r.text(); f = hashlib.sha1(u.encode()).hexdigest()[:16] + ".json"
            if r.status != 200: await route.fulfill(status=r.status, body=body, headers={"access-control-allow-origin": "*"}); return
            with open(os.path.join(SNAP, f), "w", encoding="utf-8") as h: h.write(body)
            IX[u] = f
        body = open(os.path.join(SNAP, IX[u]), encoding="utf-8").read()
        for k, fn in s.patch.items():
            if callable(fn) and re.search(k, u): body = json.dumps(fn(json.loads(body)))
        await route.fulfill(status=200, content_type="application/json", body=body, headers={"access-control-allow-origin": "*"})

    async def open(s, url=URL, wait=7000):
        await s.pg.goto(url, wait_until="load", timeout=90000)
        if CSS: await s.pg.add_style_tag(content=CSS)
        await s.pg.wait_for_timeout(wait)


def storage(tag, me=None):
    """the page's own saved leagues, with one league open and one manager marked as "you" in it"""
    L = priv("ls.json"); lg = json.loads(L["dtv_hub_leagues_v2"])
    for x in lg:
        if x["id"] == LG[tag] and me: x["me"] = me
    return {"dtv_hub_leagues_v2": json.dumps(lg), "dtv_hub_active_league_v2": LG[tag]}


async def setup():
    """adds the owner's two redraft leagues through the page's own box and keeps the page's list of leagues"""
    async with Site() as s:
        await s.open(URL + "?me=" + LG["owner"])
        for t in TAGS:
            if await s.pg.evaluate(f"[...document.getElementById('leagueSel').options].some(o=>o.value==='{LG[t]}')"): continue
            await s.pg.click("#btnOpenLeagueModal"); await s.pg.fill("#newLeagueInput", LG[t]); await s.pg.fill("#newLeagueUser", LG["owner"]); await s.pg.click("#btnAddLeague"); await s.pg.wait_for_timeout(9000)
            if await s.pg.locator("#btnCloseLeagueModal:visible").count(): await s.pg.click("#btnCloseLeagueModal")
        L = await s.pg.evaluate("({dtv_hub_leagues_v2:localStorage.dtv_hub_leagues_v2})"); json.dump(L, open(os.path.join(PRIV, "ls.json"), "w"))
        print("leagues on the page:", len(json.loads(L["dtv_hub_leagues_v2"])), "errors", s.errs)

ROWS = """()=>[...document.querySelectorAll('#projPane table tbody tr')].map(tr=>{const td=[...tr.children];if(td.length<7)return null;const b=td[0].querySelector('[data-projrange]');
 return {id:b?b.dataset.projrange:null,rk:td[0].innerText.replace(/[^0-9]/g,''),txt:td[1].innerText.replace(/\\s+/g,' ').trim(),rng:td[2].getAttribute('title')||'',proj:td[3].innerText.trim(),sl:td[4].innerText.trim(),ours:td[5].innerText.trim()}}).filter(Boolean)"""


async def table(pg, pos):
    await pg.locator(f"[data-projpos={pos}]:visible").first.click(); await pg.wait_for_timeout(900)
    for _ in range(30):
        m = pg.locator("#projPane button:visible", has_text=re.compile(r"^\s*Show more"))
        if not await m.count(): break
        await m.first.click(); await pg.wait_for_timeout(500)
    return await pg.evaluate(ROWS)


async def proj(tags):
    async def one(name, tag, patch):
        async with Site(patch, storage(tag)) as s:
            await s.open(URL + "#stats"); await s.pg.locator("[data-statssub=proj]:visible").first.click(); await s.pg.wait_for_timeout(5000)
            o = {p: await table(s.pg, p) for p in ("ALL", "K", "DST")}; o["note"] = await s.pg.evaluate("document.getElementById('projPane').innerText.slice(0,2500)")
            json.dump(o, open(os.path.join(CAP, f"proj_{name}.json"), "w"), indent=0); print(name, {k: len(v) for k, v in o.items()}, s.errs)
    if not tags:
        for v, ch in VARIANTS.items(): await one(v, "C", {rf"/v1/league/{LG['C']}$": lambda d, ch=ch: {**d, "scoring_settings": {**BASE, **ch}}})
    if tags == ["live"]: await one("nolg", "C", {"no league": True}); return                       # no league reachable, as the live site looks in a browser that can't sync: ties this copy to the deployed one
    for t in tags or TAGS: await one("league_" + t, t, {})

SEROWS = """()=>{const tb=[...document.querySelectorAll('table')].find(t=>t.offsetParent&&/RANK/i.test(t.tHead?t.tHead.innerText:'')&&/WK|Wk/.test(t.tHead.innerText));if(!tb)return null;
 return {head:[...tb.tHead.querySelectorAll('th')].map(x=>x.innerText.trim()),rows:[...tb.tBodies[0].rows].map(tr=>[...tr.cells].map(c=>[c.innerText.replace(/\\s+/g,' ').trim(),(c.getAttribute('title')||c.querySelector('[title]')?.getAttribute('title')||'')]))}}"""


async def edge(tags):
    for t in tags or ["C", "A"]:
        async with Site({}, storage(t)) as s:
            await s.open(URL + "#stats"); await s.pg.locator("[data-statssub=stream]:visible").first.click(); await s.pg.wait_for_timeout(5000); o = {}
            for pos in ("QB", "RB", "WR", "TE", "DST", "K"):
                b = s.pg.locator("button:visible", has_text=re.compile("^D/ST$" if pos == "DST" else f"^{pos}$")).first; await b.click(); await s.pg.wait_for_timeout(700)
                for win in ("next4", "this"):
                    await s.pg.locator(f"[data-sfpre={win}]:visible").first.click(); await s.pg.wait_for_timeout(900); o[f"{pos}|{win}"] = await s.pg.evaluate(SEROWS)
                if pos in ("QB", "RB", "WR", "TE"):
                    for m in ("fpa", "pae"):
                        await s.pg.locator("[data-sfpre=next4]:visible").first.click(); await s.pg.locator(f"[data-sfmetric={m}]:visible").first.click(); await s.pg.wait_for_timeout(700); o[f"{pos}|{m}"] = await s.pg.evaluate(SEROWS)
                    await s.pg.locator("[data-sfmetric=edge]:visible").first.click(); await s.pg.wait_for_timeout(300)
            json.dump(o, open(os.path.join(CAP, f"edge_{t}.json"), "w"), indent=0); print(t, {k: (len(v["rows"]) if v else None) for k, v in o.items()}, s.errs)


def pairings(tag):
    """this week's opponents. From the brackets where the owner is still in it (SB_PRIV/pairs.json), else neighbours by roster number: the page's arithmetic doesn't care who plays whom"""
    p = os.path.join(PRIV, "pairs.json"); P = json.load(open(p)).get(tag) if os.path.exists(p) else None
    def fn(d):
        ix = {}
        for i, pr in enumerate(P or []): ix.update({r: i + 1 for r in pr})
        rest = sorted(m["roster_id"] for m in d if m["roster_id"] not in ix); ix.update({r: 50 + k // 2 for k, r in enumerate(rest)})
        for m in d: m["matchup_id"] = ix[m["roster_id"]]
        return d
    return {rf"/v1/league/{LG[tag]}/matchups/{WEEK}": fn}


async def match(tags):
    import urllib.request
    for t in tags or TAGS:
        users = json.load(urllib.request.urlopen(f"https://api.sleeper.app/v1/league/{LG[t]}/users")); ros = json.load(urllib.request.urlopen(f"https://api.sleeper.app/v1/league/{LG[t]}/rosters")); nm = {u["user_id"]: u["display_name"] for u in users}; out = {}
        for r in ros:
            me = nm.get(r["owner_id"])
            if not me: continue
            async with Site(pairings(t), storage(t, me)) as s:
                await s.open(URL + "#league", 6000); await s.pg.locator("[data-lgsub=season]:visible").first.click()
                for _ in range(24):
                    await s.pg.wait_for_timeout(500); x = await s.pg.evaluate("document.body.innerText")
                    if "Your lineup check" in x and "Win chances" in x and "Loading" not in x[x.find("Matchups"):x.find("Title odds")]: break
                await s.pg.wait_for_timeout(700); x = await s.pg.evaluate("document.body.innerText"); i = x.find("Matchups\n"); out[str(r["roster_id"])] = x[i:i + 9000]
                if s.errs: print(t, r["roster_id"], s.errs)
        json.dump(out, open(os.path.join(CAP, f"match_{t}.json"), "w"), indent=0); print(t, len(out), "teams read;", sum("Your lineup check" in v for v in out.values()), "with a lineup check")

def results_in(tag, part, seen):
    """last week's playoff games settled in the bracket by their scores, and this week's opponents written in: what Sleeper does itself once it gets to it"""
    pts = {m["roster_id"]: m["points"] for m in priv(f"wk{WEEK - 1}_{tag}.json")}
    def fn(b):
        by = {e["m"]: e for e in b}; now = max(1, WEEK - priv_start(tag) + 1)
        for e in b:
            if e["r"] == now - 1 and e.get("t1") and e.get("t2") and e.get("w") is None: a, c = e["t1"], e["t2"]; e["w"], e["l"] = (a, c) if pts[a] > pts[c] else (c, a)
        for e in b:
            if e["r"] == now:
                for k in ("t1", "t2"):
                    f = e.get(k + "_from")
                    if e.get(k) is None and f: e[k] = by[f["w"]]["w"] if "w" in f else by[f["l"]]["l"]
        return b
    return fn


def priv_start(tag):
    for u, f in IX.items():
        if u.endswith("/league/" + LG[tag]): return json.load(open(os.path.join(SNAP, f), encoding="utf-8"))["settings"]["playoff_week_start"]


async def title(tags):
    """the Matchups line and the Title odds card as the page has them on Tuesday, and with last week's results filled in on the way (needs SB_PRIV/wk15_<tag>.json, Sleeper's matchups of the week before)"""
    for t in tags or ["C", "E", "F"]:
        o = {}
        for lab, P in (("as it is", {}), ("with last week's results", {**pairings(t), **{rf"/league/{LG[t]}/{p}": results_in(t, p, o) for p in ("winners_bracket", "losers_bracket")}})):
            async with Site(P, storage(t, LG["owner"])) as s:
                await s.open(URL + "#league", 6000); await s.pg.locator("[data-lgsub=season]:visible").first.click(); await s.pg.wait_for_timeout(9000); x = await s.pg.evaluate("document.body.innerText"); i, j = x.find("Matchups\n"), x.find("Title odds\n")
                rows = re.findall(r"^(.+?)(?: (YOU))?\t(<?>?\d+%)\t(<?>?\d+%)\t(.+)$", x[j:j + 2500], re.M); o[lab] = dict(idle=x[i:i + 700], odds=[[y == "YOU", a, b, w] for _, y, a, b, w in rows])
        json.dump(o, open(os.path.join(CAP, f"title_{t}.json"), "w"), indent=0)
        for lab, v in o.items(): print(f"League {t}, {lab}: 'Knocked out' on the page: {'Knocked out' in v['idle']}; teams with title odds {len(v['odds'])}; the owner {next(((a, b) for y, a, b, w in v['odds'] if y), None)}")


CHROWS = """()=>{const t=[...document.querySelectorAll('table')].find(t=>t.offsetParent&&/KTC VS FC/i.test(t.tHead?.innerText||''));if(!t)return null;
 return [...t.tBodies[0].rows].filter(r=>r.cells.length>6).map(r=>{const c=[...r.cells],b=c[1].querySelector('button[data-player]');return {chip:(c[1].querySelector('[class*=pos-]')||{}).innerText||'',name:b?b.innerText.trim():c[1].innerText.split('\\n')[1]||'',
  txt:c[1].innerText,tags:[...c[1].querySelectorAll('.strat-pill,[data-stratwhy]')].map(e=>[e.innerText.trim(),e.getAttribute('data-stratwhy')||'']),odds:[c[3].innerText.trim(),(c[3].querySelector('[title]')||{title:''}).title],src:c[4].innerText.trim(),gap:c[5].innerText.trim(),val:c[6].innerText.trim()}})}"""


async def more(pg):
    for _ in range(40):
        m = pg.locator("button:visible", has_text=re.compile(r"^\s*Show more"))
        if not await m.count(): return
        await m.first.click(); await pg.wait_for_timeout(350)


async def chart(tags):
    """the Trade Chart: every row's value, the two sources beside it, the C: / R: tags with their reasons; and the pick-odds fold above it"""
    for t in tags or TAGS:
        async with Site({}, storage(t)) as s:
            await s.open(URL + "#chart", 9000); await more(s.pg); r = await s.pg.evaluate(CHROWS)
            p = await s.pg.evaluate("(()=>{const d=[...document.querySelectorAll('details')].find(e=>/What a rookie pick usually becomes/.test(e.innerText));if(!d)return '';d.open=true;return d.innerText})()")
            json.dump({"rows": r, "picks": p}, open(os.path.join(CAP, f"chart_{t}.json"), "w"), indent=0); print(t, len(r or []), "rows,", sum(bool(x["tags"]) for x in r), "with a tag,", len(p), "letters of pick odds", s.errs)


async def sells(tags):
    """Scout & Waivers, Signals, whole league: the card of players past their position's age line, with the odds printed for each"""
    for t in tags or TAGS:
        async with Site({}, storage(t)) as s:
            await s.open(URL + "#scout", 8000); await s.pg.locator("button[data-scsub=signals]:visible").last.click(); await s.pg.wait_for_timeout(900); await s.pg.locator("[data-bsview=all]:visible").first.click(); await s.pg.wait_for_timeout(1200)
            for _ in range(8):
                m = s.pg.locator("[data-scoutall]:visible", has_text=re.compile("^Show all"))
                if not await m.count(): break
                await m.first.click(); await s.pg.wait_for_timeout(400)
            x = await s.pg.evaluate("document.body.innerText"); i = x.upper().find("SELL · AGE\n"); json.dump(x[i:i + 9000], open(os.path.join(CAP, f"sells_{t}.json"), "w")); print(t, i, s.errs)


async def rookies(tags):
    """Models, Rookies: the Year 2-3 odds table of every position and class the page lists"""
    async with Site({}, storage("A")) as s:
        o = {}
        for pos, h in (("QB", "qbs"), ("WR", "rookies"), ("RB", "rbs"), ("TE", "tes")):
            await s.open(URL + "?" + h + "#" + h, 6000)
            sel = s.pg.locator("select:visible", has_text="(live)").first; yrs = await sel.evaluate("e=>[...e.options].map(o=>[o.value,o.text.trim()]).filter(o=>/^20/.test(o[1]))")
            for v, y in yrs:
                sel = s.pg.locator("select:visible", has_text="(live)").first; await sel.select_option(v); await s.pg.wait_for_timeout(500)
                for _ in range(8):
                    m = s.pg.locator("button:visible", has_text=re.compile(r"^\s*Show (all|more|the)", re.I))
                    if not await m.count(): break
                    await m.first.click(); await s.pg.wait_for_timeout(300)
                o[f"{pos}|{y[:4]}"] = await s.pg.evaluate("""()=>{const t=[...document.querySelectorAll('table')].find(t=>t.offsetParent&&/PLAYER/i.test(t.tHead?.innerText||'')&&/PROJ|BEST/i.test(t.tHead.innerText));if(!t)return null;
                  return {head:[...t.tHead.querySelectorAll('th')].map(x=>x.innerText.trim()),rows:[...t.tBodies[0].rows].filter(r=>r.dataset.y2open).map(r=>({id:r.dataset.y2open,c:[...r.cells].map(c=>c.innerText.replace(/\\s+/g,' ').trim()),t:[...r.cells].map(c=>c.title||'')}))}}""")
        json.dump(o, open(os.path.join(CAP, "rookies.json"), "w"), indent=0); print({k: (len(v["rows"]) if v else None) for k, v in o.items()}, s.errs)


if __name__ == "__main__": asyncio.run({"setup": setup}[sys.argv[1]]() if sys.argv[1] == "setup" else {"proj": proj, "edge": edge, "match": match, "title": title, "chart": chart, "sells": sells, "rookies": rookies}[sys.argv[1]](sys.argv[2:]))
