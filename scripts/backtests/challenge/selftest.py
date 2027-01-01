#!/usr/bin/env python3
"""score.py and lock.py on made-up results: what they say, and every slip that must stop them (Fable's plants of Jan 1 2027 among them). `python3 -W ignore score.py --selftest`. Reads no real result."""
import datetime, json, os, shutil, sys, tempfile
import numpy as np, pandas as pd
import lock, score as S
HERE, J, M6 = S.HERE, S.J, S.M6; SITE = os.path.abspath(os.path.join(HERE, "..", "..", "..")); bad = 0


def ok(nm, c, x=""):
    global bad; bad += not c; print(("ok   " if c else "FAIL ") + nm + ("" if c else f" :: {str(x)[:400]}"))


def stops(nm, f, word):
    try: f()
    except (AssertionError, SystemExit, ValueError) as e: ok(nm, word in str(e), e); return
    ok(nm, False, "it went through")


def night(t, **kw):
    """a copy of this folder after a made-up draft night: the class of 2027 locked again on dealt picks, five of December's men undrafted, and every later class moved half way to made-up results (they must not be taken)"""
    here = os.path.join(t, "challenge"); shutil.copytree(HERE, here, ignore=shutil.ignore_patterns("__pycache__")); site = os.path.join(t, "site"); os.makedirs(os.path.join(site, "data"))
    for f in ("rookies-beta.json", "rookie-adp.json"): shutil.copy(os.path.join(SITE, "data", f), os.path.join(site, "data", f))
    P = json.load(open(os.path.join(SITE, "data", "prospects-beta.json"))); g = np.random.default_rng(5); f = os.path.join(site, "data", "rookie-adp.json"); A = json.load(open(f)); some = [[r[0], p, 1.0 + i] for p, d in P["pos"].items() for i, r in enumerate(x for x in d["rows"] if x[1] == 2027)][:12]
    A["classes"]["2027"] = {k: {"n": 3, "p": some} for k in ("oneqb", "sf")}; json.dump(A, open(f, "w"))      # the ADP job runs all that evening and writes a class from its third draft on
    for d in P["pos"].values():
        i = {k: j for j, k in enumerate(d["fields"])}; new = [r for r in d["rows"] if r[1] == 2027]
        for r in d["rows"]:
            if r[1] in (2025, 2026): r[i["pb"]] = round(r[i["pb"]] / 2 + 10 * g.random(), 1)
        d["rows"] = [r for r in d["rows"] if r[1] != 2027] + new[:-1]
    at = iter(g.permutation(np.arange(1, 260))); N = [(p, r) for p, d in P["pos"].items() for r in d["rows"] if r[1] == 2027]; new = {id(r): int(next(at)) for _, r in N}; took = {f"{r[0].lower()}|{p}": {"pick": new[id(r)], "rd": 1 + new[id(r)] // 37} for p, r in N}
    page = lambda: json.dump(P, open(os.path.join(site, "data", "prospects-beta.json"), "w")); list_ = lambda t: json.dump({"season": 2027, "whole": True, "picks": t}, open(os.path.join(site, "draft_latest.json"), "w")); go = lambda: lock.lock(site, "2027-05-01", here)
    page(); stops("before the draft is whole there is nothing to lock", go, "nothing to lock"); list_(took); stops("the draft is whole and the page still has December's picks: not locked as real ones", go, "doesn't have the draft's picks yet")
    for _, r in N: r[2] = new[id(r)]
    page(); stops("nor with the picks' numbers in and no round", go, f"yet for {len(N)} of {len(N)} men")
    for _, r in N: r[3] = 1 + r[2] // 37
    r = N[0][1]; r[2], was = 300, r[2]; page(); stops("nor with one man's pick wrong", go, f"yet for 1 of {len(N)} men"); r[2] = was; page(); k = f"{r[0].lower()}|{N[0][0]}"; list_({("somebody else|" + N[0][0] if x == k else x): v for x, v in took.items()}); stops("nor with another man at his pick on the draft's list", go, "somebody else")
    open(os.path.join(here, "names.csv"), "w").write(f"class,pos,name,other,is\n2027,{N[0][0]},{r[0]},Somebody Else,same\n"); list_({**{("somebody else|" + N[0][0] if x == k else x): v for x, v in took.items()}, "extra back|RB": {"pick": 261, "rd": 7}, "a kicker|K": {"pick": 262, "rd": 7}}); stops("nor with a drafted back who isn't on the page", go, "1 drafted men of 2027 aren't on the page: extra back RB at 261"); held = P["pos"]["TE"]["rows"]; P["pos"]["TE"]["rows"] = [r for r in held if r[1] != 2027]; page(); stops("nor with a position whose model failed that night", go, "aren't on the page"); P["pos"]["TE"]["rows"] = held; page()
    open(os.path.join(here, "names.csv"), "a").write("2027,RB,Extra Back,a fullback,off\n"); rows = go(); ok("a name somebody looked up is no reason to stop, nor a man the page leaves out on purpose", len(rows) == len(N)); ok("three drafts under way that evening are no ADP: 2027's is June 1's", all(r[-1] == r[-2] == "" for r in rows), rows[:2]); os.remove(os.path.join(here, "names.csv")); list_(took); ok("draft night's file holds the class of 2027 alone, on real picks", {(r[0], r[1], r[5]) for r in rows} == {("prospects", 2027, "real")}, {(r[0], r[1], r[5]) for r in rows})
    stops("and can't be written twice", lambda: lock.lock(site, "2027-05-02", here), "nothing to lock"); L = pd.DataFrame(rows).iloc[:, :5]; L.columns = [*J, "name", "pick"]; stops("a lock without its slot odds stops the count", lambda: S.files(here), "--rivals")
    lock.put("rivals_2027-05-01.csv", [*J, "name", "pick", *S.S6, "ppg"], [[*r, *np.round(np.clip(90 - 12 * np.log(r[4]) - 8 * np.arange(6), 1, 99), 2), ""] for r in L.values.tolist()], here); return here, site


def main():
    S.DRAWS = 600      # enough to tell ahead from level on results made to be one or the other; the count itself draws 4,000
    with tempfile.TemporaryDirectory() as t:
        here, site = night(t); T = S.files(here); A = T[T.pick_is == "real"].reset_index(drop=True); g = np.random.default_rng(3); first = pd.read_csv(os.path.join(HERE, "locked_2026-12-31.csv"))
        x = A[A["class"] <= 2026].merge(first, on=[*J, "name", "pick"], suffixes=("", "_1")); ok("the classes of 2025 and 2026 come from the first lock, whatever a later file says", len(x) == (first["class"] <= 2026).sum() and (x.points == x.points_1).all(), len(x))
        late = datetime.date(2030, 2, 1)
        def run(result, classes=(2025, 2026, 2027), other=None, edit=None, known=None, today=late):
            z = through(A.assign(result=np.asarray(result, float)))[[*J, "name", "pick", "result", "through"]]; z = z[z["class"].isin(classes)]; z = edit(z.copy()) if edit else z; z.to_csv(f"{t}/r.csv", index=False)
            if other is not None: other.to_csv(f"{t}/o.csv", index=False)
            return S.book(f"{t}/r.csv", f"{t}/o.csv" if other is not None else None, here, known if known is not None else {lock.sha(f"{t}/o.csv")[:16]} if other is not None else set(), today)
        dealt = g.gamma(1.2, 5, len(A)); mine = (A.points + g.normal(0, .5, len(A))).clip(0, 40); slot = (20 - 3 * np.log(A.pick) + g.normal(0, .5, len(A))).clip(0, 40); two = (A[S.P6].sum(axis=1) / 20 + g.normal(0, .3, len(A))).where(A.model == "rookies", slot).clip(0, 40)
        a, b, c, d = (S.told(*run(r)) for r in (mine, slot, dealt, two)); heads = lambda o: [l for l in o if "headline" in l]
        ok("results that follow our points: ahead, shown, in both models", len(heads(a)) == 2 and all("-> ahead, shown" in l for l in heads(a)), heads(a)); ok("results that follow the pick: Prospects behind it, shown", "-> behind, shown" in heads(b)[0], heads(b)); ok("results dealt at random: level", all("-> level" in l for l in heads(c)), heads(c))
        ok("rookies' results that follow slot and points a game: ours is behind, shown, though it still leads the slot alone", "-> behind, shown" in heads(d)[1] and "-> ahead" in next(l for l in d[d.index(heads(d)[1]):] if "NFL draft order" in l), d)
        ok("the headline is the draft for Prospects, slot and points a game for Rookies", "NFL draft order" in heads(a)[0] and "points a game together" in heads(a)[1], heads(a)); ok("odds: better than the rival's when the results are ours", all(" -0." in l for l in a if "log loss" in l and "slot alone" in l), a)
        ok("the ADP has classes enough in Rookies, and waits for 2027's in Prospects", "only 2 of 3 classes" in next(l for l in a if "one-quarterback" in l) and "no verdict" not in [l for l in a if "one-quarterback" in l][1], [l for l in a if "one-quarterback" in l])
        june = lambda c, day, out="2027-06-01": (json.dump({**json.load(open(f"{t}/a.json")), "built": day}, open(f"{t}/a.json", "w")), lock.adp(c, f"{t}/a.json", out, here))
        json.dump({"classes": {"2027": {k: {"n": 30, "p": [[r.name.replace("Jr.", "").strip(), r.pos, float(i + 1)] for i, r in enumerate(A[A["class"] == 2027].sort_values("pick")[["name", "pos"]].head(40).itertuples(index=False))]} for k in ("oneqb", "sf")}}}, open(f"{t}/a.json", "w")); stops("the ADP of another day isn't June 1's", lambda: june(2027, "2027-08-20T15:04Z"), "built 2027-08-20"); stops("a class locked with its ADP beside it gets no second one", lambda: june(2026, "2027-06-01T15:04Z"), "no day was named"); june(2027, "2027-06-01T15:04Z"); q = S.told(*run(mine)); ok("with June's ADP in, Prospects has its verdict on it", "no verdict" not in next(l for l in q if "one-quarterback" in l), q); stops("a class gets its ADP once", lambda: june(2027, "2027-06-02T15:04Z", "2027-06-02"), "already")
        h3 = os.path.join(t, "third"); shutil.copytree(here, h3); w = A[(A["class"] == 2026) & (A.model == "prospects")].head(3); lock.put("adp_2027-07-01.csv", ["class", "pos", "name", "adp_one_qb", "adp_superflex", "drafts_one_qb", "drafts_superflex"], [[2026, r.pos, r.name_, 1.0, 1.0, 9, 9] for r in w.rename(columns={"name": "name_"}).itertuples()], h3); stops("and a file that brings a second one stops the count", lambda: S.files(h3), "a second ADP")
        one = S.told(*run(mine, (2025,))); ok("one class over: no verdict, whatever it says", "only 1 of 3 classes" in heads(one)[0] and "shown" not in " ".join(one), one)
        q, gone = run(mine); ok("December's list is counted beside the real picks, never in the headline", any("as December expected it" in l and f"{len(gone)} never drafted" in l for l in a) and len(gone) == 4 and f"{int(((A.model == 'prospects')).sum())} men" in heads(a)[0], (len(gone), heads(a)[0]))
        ok("an odds of 0 that comes in costs a lot and isn't infinite", np.isfinite(S.loss(q.assign(result=39.0), M6)).all() and (q[M6] == 0).any().any()); ok("no ADP: last, level with the others who have none", all(z[z.adp_one_qb.isna()].adp.nunique() <= 1 and (not z.adp_one_qb.notna().any() or not z.adp_one_qb.isna().any() or z[z.adp_one_qb.isna()].adp.max() < z[z.adp_one_qb.notna()].adp.min()) for _, z in q.groupby([*J, "pick_is"])))
        def page(z): z = z.sort_values("ours", ascending=False); v = [(-r.points, -r.mark3, -r.mark2, -r.mark1, r.pick) for r in z.itertuples()]; return v == sorted(v)
        ok("the page's own order: points, then the odds at the third, second and first mark, then the pick", all(page(z) for _, z in q.groupby([*J, "pick_is"])))
        sys.path[:0] = [os.path.join(S.BT, d) for d in ("b2s_forms", "rookies_v2", "prospects_v3")]; from nextup import pairs; w = q[(q.model == "prospects") & (q.pos == "WR") & (q.pick_is == "real")]; U = pairs(w.ours.values, w.result.values, w["class"].values, np.ones(len(w), bool)); V = {k: S.share(z.ours.values, z.result.values) for k, z in w.groupby("class")}; ok("the pairs are counted as rookies_v2/nextup.py counts them", all(np.allclose(U[k], V[k]) for k in U), (U, V))
        x = A[(A["class"] == 2027)].head(1).assign(name="Extra Back", pos="RB", pick=261); plus = lambda z: pd.concat([z, through(x.assign(result=9.0))[z.columns]]); stops("a drafted man who was never on the page", lambda: run(mine, edit=plus), "never locked"); open(os.path.join(here, "names.csv"), "w").write("class,pos,name,other,is\n2027,RB,Extra Back,a fullback,off\n"); ok("looked up: he is counted for nobody", len(run(mine, edit=plus)[0]) == len(run(mine)[0]))
        open(os.path.join(here, "names.csv"), "w").write(f"class,pos,name,other,is\n2027,{A[A['class'] == 2027].pos.iloc[0]},{A[A['class'] == 2027].name.iloc[0]},not liked,off\n"); stops("but a locked man can't be left out that way", lambda: run(mine), "not in RESULTS"); os.remove(os.path.join(here, "names.csv"))
        sys.path[:0] = [os.path.join(S.BT, d) for d in ("b2s_forms", "rookies_v2", "prospects_v3")]; import live_on_b2s as LB; real = LB.frame; LB.frame = lambda p: (real(p)[0].assign(best_two=lambda d: d.best_two.where(d.yr != 2023)),); stops("a class the page has learned from, with its results still blank", lambda: S.learn("WR", 2023, ()), "aren't in the builders' files"); LB.frame = lambda p: (real(p)[0].assign(best_two=lambda d: d.best_two.where(d.yr != 2023, 0.0)),); stops("or all of them 0", lambda: S.learn("WR", 2023, ()), "aren't in the builders' files"); LB.frame = real; ok("and the real files pass", len(S.learn("WR", 2023, ())[0]) > 300)
        # every slip that must stop it
        new = A.index[(A["class"] == 2027)]; stops("one man listed three times", lambda: run(mine, edit=lambda z: pd.concat([z, z.head(1), z.head(1)])), "twice"); stops("half of 2027 missing", lambda: run(mine, edit=lambda z: z.drop(new[::2])), "not in RESULTS"); stops("a blank result", lambda: run(mine, edit=lambda z: z.assign(result=z.result.where(z.index != 5))), "blank"); stops("season totals in place of points a game", lambda: run(mine * 16), "isn't points a game")
        stops("two men's names changed round", lambda: run(mine, edit=lambda z: z.assign(name=[*z.name.values[1::-1], *z.name.values[2:]])), "another name at that pick"); stops("a man nobody locked", lambda: run(mine, edit=lambda z: pd.concat([z, z.tail(1).assign(name="Somebody Else", pick=261)])), "never locked")
        undrafted = gone.iloc[0]; stops("a December man drafted at another position", lambda: pos_moved(t, here, A, mine, undrafted, late, "again"), "same man")
        T2, g2 = pos_moved(t, here, A, mine, undrafted, late, "known", "same"); ok("looked up: he is left out of December's list, and isn't called undrafted", undrafted["name"] not in set(g2.name) and not ((T2.pick_is == "expected") & (T2.name == undrafted["name"])).any() and len(g2) == len(gone), list(g2.name)); T2, g2 = pos_moved(t, here, A, mine, undrafted, late, "other", "two"); ok("looked up as two men: December's one was never drafted", undrafted["name"] in set(g2.name) and len(g2) == len(gone) + 1, list(g2.name))
        a2, last = A[(A["class"] == 2027) & (A.pos != undrafted.pos)].iloc[0], undrafted["name"].split()[-1]; stops("a drafted man December never had, with the surname of one nobody drafted", lambda: surname(t, here, A, mine, a2, last, late, "sur1"), "same man"); g3 = surname(t, here, A, mine, a2, last, late, "sur2", (undrafted["name"], "two"))[1]; ok("looked up: two men, and the count goes on", undrafted["name"] in set(g3.name), list(g3.name))
        stops("results of another span", lambda: run(mine, edit=lambda z: z.assign(through=z.through - 1)), "is scored on results through the season of"); stops("a class scored before its last season is over", lambda: run(mine, today=datetime.date(2029, 12, 1)), "isn't over on"); half = A.merge(A[["class", "pos", "pick"]].drop_duplicates().assign(y=lambda d: g.gamma(1.2, 5, len(d)).clip(0, 40)), on=["class", "pos", "pick"]).set_index(A.index).y; stops("Rookies' results copied from Prospects'", lambda: run(half), "to the last man")
        L = pd.read_csv(f"{here}/locked_2026-12-31.csv"); L.loc[0, "points"] += 1; keep = open(f"{here}/locked_2026-12-31.csv", "rb").read(); L.to_csv(f"{here}/locked_2026-12-31.csv", index=False); stops("a locked file somebody touched", lambda: run(mine), "changed since"); open(f"{here}/locked_2026-12-31.csv", "wb").write(keep)
        O = A[(A.model == "prospects") & (A["class"] <= 2026)].sample(frac=.6, random_state=1); O = pd.DataFrame(dict(ver=O["class"], yr=O["class"], pos=O.pos, name=O.name, score=99 - O.pick / 4)); o = S.told(*run(mine, other=O)); ok("another list is read on the men both rate", any("the other list" in l and f"{len(O)} men" in l and "only 2 of 3" in l for l in o), [l for l in o if "other" in l])
        stops("another list as ranks, best man 1", lambda: run(mine, other=O.assign(score=O.score.rank(ascending=False))), "ranks, not scores"); stops("a list nobody named before", lambda: run(mine, other=O, known=S.OTHERS), "isn't one named")
    print(f"{bad} failed"); sys.exit(bad > 0)


def through(z): return z.assign(through=z["class"] + z.model.map(S.LAST))


def again(h2):
    s = open(os.path.join(h2, "locked.sha256")).read().splitlines(); open(os.path.join(h2, "locked.sha256"), "w").write("\n".join(f"{lock.sha(os.path.join(h2, l.split()[1]))}  {l.split()[1]}" for l in s) + "\n")


def surname(t, here, A, mine, man, last, day, folder, told=None):
    """a man of draft night's lock, not of December's, gets a first name nobody has and that surname"""
    h2 = os.path.join(t, folder); shutil.copytree(here, h2); name = f"Zzyzx {last}"
    for f in [x for x in os.listdir(h2) if x.endswith("2027-05-01.csv")]: L = pd.read_csv(os.path.join(h2, f)); hit = (L["class"] == 2027) & (L.pos == man.pos) & (L.name == man["name"]); hit.any() and (L.assign(name=L.name.where(~hit, name)).to_csv(os.path.join(h2, f), index=False))
    again(h2); told and open(os.path.join(h2, "names.csv"), "w").write(f"class,pos,name,other,is\n2027,,{name},{told[0]},{told[1]}\n"); z = through(A.assign(result=mine))[[*J, "name", "pick", "result", "through"]]; z.loc[(z["class"] == 2027) & (z.pos == man.pos) & (z.name == man["name"]), "name"] = name; z.to_csv(f"{t}/r3.csv", index=False); return S.book(f"{t}/r3.csv", None, h2, today=day)


def pos_moved(t, here, A, mine, man, day, folder, told=None):
    """the same man (the one whose name he takes joins the undrafted), drafted and locked that night under another position: December's line must not be called 'never drafted'"""
    h2 = os.path.join(t, folder); shutil.copytree(here, h2); f = sorted(x for x in os.listdir(h2) if x.startswith("locked_"))[-1]; L = pd.read_csv(os.path.join(h2, f)); i = L.index[L.pos != man.pos][0]; was = (L.pos[i], L.name[i], L.pick[i]); L.loc[i, "name"] = man["name"]; L.to_csv(os.path.join(h2, f), index=False)
    r = [x for x in os.listdir(h2) if x == "rivals_2027-05-01.csv"][0]; R = pd.read_csv(os.path.join(h2, r)); R.loc[(R.pos == was[0]) & (R.name == was[1]), "name"] = man["name"]; R.to_csv(os.path.join(h2, r), index=False); again(h2); told and open(os.path.join(h2, "names.csv"), "w").write(f"class,pos,name,other,is\n2027,,{man['name']},{man['name']},{told}\n")
    z = through(A.assign(result=mine))[[*J, "name", "pick", "result", "through"]]; z.loc[(z["class"] == 2027) & (z.pos == was[0]) & (z.name == was[1]), "name"] = man["name"]; z.to_csv(f"{t}/r2.csv", index=False); return S.book(f"{t}/r2.csv", None, h2, today=day)


if __name__ == "__main__": main()
