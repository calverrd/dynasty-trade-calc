"""K and D/ST, third look (PLAN.md): season weights and the cold week for K2 (NUMBERS R67), cold by place, the pace pulls (P11-P13), a green or stand-in quarterback
for D/ST, and how the shipped numbers are calibrated. Rows, base and measure are kdst_v2's (imported, not copied). Each test writes out/<test>.txt.
usage: RAW_DIR=... LAB_DIR=... python3 lab.py {a|b|c|d|e|f|h|calib}"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "kdst_v2"))
import forms as F   # noqa: E402  K2, ALPHA, FIRST, fit, walk, compare, line; KL = the pinned kdst_log
RAW, LAB, KL = F.RAW, F.LAB, F.KL
T = pd.read_pickle(f"{LAB}/kd/table.pkl"); T["dimp"] = T.dimp_k
G = pd.read_csv(f"{RAW}/games.csv", low_memory=False); G = G[(G.game_type == "REG") & (G.season >= 1999)].copy(); G["h"], G["a"] = G.home_team.map(KL.tk), G.away_team.map(KL.tk)
OUT = []; say = lambda t="": (print(t, flush=True), OUT.append(str(t)))
K2 = list(F.K2); CTL = ["dimp_d", "own_d", "opp_d"]


def fitw(X, y, w=None, a=F.ALPHA):
    """forms.fit with row weights (scaled to average 1, so the penalty means what it does unweighted); w None = forms.fit itself"""
    if w is None: return F.fit(X, y)
    w = w / w.mean(); m = (X * w[:, None]).sum(0) / w.sum(); s = np.sqrt((((X - m) ** 2) * w[:, None]).sum(0) / w.sum()); s[s == 0] = 1; Z = (X - m) / s; ym = (y * w).sum() / w.sum()
    b = np.linalg.solve(Z.T @ (Z * w[:, None]) + a * np.eye(X.shape[1]), Z.T @ (w * (y - ym))); c = b / s; return c, float(ym - m @ c)


def walk(D, p, cols, years, first=F.FIRST, newest=None, half=None):
    """season S by a fit on first..S-1 (or the newest `newest` seasons, or half-life weights). p = 'k' or 'd'. Returns the projection, aligned with D"""
    out = pd.Series(np.nan, index=D.index); ok = D[p].notna() & D[f"live_{p}"].notna() & D[cols].notna().all(axis=1)
    for S in years:
        tr = ok & D.season.between(max(first, S - newest) if newest else first, S - 1); te = (D.season == S) & D[f"live_{p}"].notna() & D[cols].notna().all(axis=1)
        w = None if half is None else (0.5 ** ((S - 1 - D.loc[tr, "season"].values) / half))
        c, c0 = fitw(D.loc[tr, cols].values.astype(float), (D.loc[tr, p] - D.loc[tr, f"lg_{p}"]).values, w); out[te] = D.loc[te, f"lg_{p}"] + D.loc[te, cols].values.astype(float) @ c + c0
    return out


def weights(D, p, cols, last=2025, **kw):
    ok = D[p].notna() & D[f"live_{p}"].notna() & D[cols].notna().all(axis=1) & D.season.between(max(F.FIRST, last + 1 - kw["newest"]) if kw.get("newest") else kw.get("first", F.FIRST), last)
    w = None if kw.get("half") is None else 0.5 ** ((last - D.loc[ok, "season"].values) / kw["half"]); c, c0 = fitw(D.loc[ok, cols].values.astype(float), (D.loc[ok, p] - D.loc[ok, f"lg_{p}"]).values, w)
    return ", ".join(f"{n} {v:+.4f}" for n, v in zip(cols, c)) + f", constant {c0:+.4f} (n {int(ok.sum())})"


def score(D, cand, base, p, years, k=1, wk=18):
    d = D[D.season.isin(list(years)) & (D.week <= wk) & D[p].notna() & D[cand].notna() & D[base].notna()]; r = F.compare(d, cand, base, p, level=100 - 5 / k)
    r["moved"] = int((np.abs(d[cand] - d[base]) > 1e-9).sum()); r["by"] = {s: F.compare(g, cand, base, p, nb=2)["dp"] for s, g in d.groupby("season")} if len(set(d.season)) > 1 else {}
    return r


def show(lab, r, k=1):
    say(F.line(lab, r).replace("better in", f"({100 - 5 / k:.2f}% range) better in", 1)); say(" " * 31 + f"rows moved {r['moved']} of {r['n']}" + ("" if not r["by"] else " | pairs gain by season " + " ".join(f"{s}:{v:+.1f}" for s, v in r["by"].items())))
    assert r["moved"] > 0, f"{lab}: the candidate moves no row"


def outdoors():
    """T['outd'] = an outdoor stadium (roof 'outdoors'), as forms.table's cold uses it; T['home'] = the game's home team"""
    o = {}; h = {}
    for r in G.itertuples():
        for t in (r.h, r.a): o[(r.season, int(r.week), t)] = float(r.roof == "outdoors"); h[(r.season, int(r.week), t)] = r.h
    T["outd"] = [o[(s, w, t)] for s, w, t in zip(T.season, T.week, T.tm)]; T["home"] = [h[(s, w, t)] for s, w, t in zip(T.season, T.week, T.tm)]
    assert np.allclose(T.outd * (T.week >= 13), T.cold), "cold at Week 13 is not the table's column"
    r = {}
    for g in G.itertuples():
        for t in (g.h, g.a): r[(g.season, int(g.week), t)] = float(g.roof in ("open", "closed"))
    T["ret"] = [r[(s, w, t)] for s, w, t in zip(T.season, T.week, T.tm)]; T["indoor"] = T.dome + T.ret


def k2base(years):
    b = walk(T, "k", K2, years); f = F.walk(T, "k", years); m = b.notna() | f.notna(); assert np.allclose(b[m], f[m], atol=1e-10, equal_nan=True), "walk() is not forms.walk()"; return b


def pulls():
    """own pace and opponent effect at other pulls, rebuilt as forms.table builds them: T[own_k<P>], T[own_d<P>], T[opp_d<Q>]"""
    R = pd.read_pickle(f"{LAB}/kd/rows.pkl"); rows = []
    for y in range(1999, 2027):
        K = R["k"][R["k"].season == y]; D = R["d"][R["d"].season == y]; kk = pd.DataFrame({"t": K.tm.values, "w": K.w.values, "p": [KL.k_points(r) for r in K.to_dict("records")]}); dd = pd.DataFrame({"t": D.tm.values, "o": D.opp.values, "w": D.w.values, "p": [KL.def_points(r) for r in D.to_dict("records")]})
        for w in range(3, int(kk.w.max()) + 1):
            k, d = kk[kk.w < w], dd[dd.w < w]; lk, ld = k.p.mean(), d.p.mean(); ak = k.groupby("t").p.agg(["sum", "size"]); a = d.groupby("t").p.agg(["sum", "size"])
            ex = (d.t.map(a["sum"]) - d.p) / (d.t.map(a["size"]) - 1).replace(0, np.nan); e = (d.p - ex.fillna(ld)).groupby(d.o).agg(["sum", "size"]); o = {"season": y, "week": w}
            x = pd.DataFrame({"tm": sorted(set(ak.index) | set(a.index) | set(e.index))}).assign(**o)
            for P in (4, 8, 16): x[f"own_k{P}"] = x.tm.map((ak["sum"] + P * lk) / (ak["size"] + P) - lk)
            for P in (8, 16, 32): x[f"own_d{P}"] = x.tm.map((a["sum"] + P * ld) / (a["size"] + P) - ld)
            for Q in (4, 8, 16): x[f"oe{Q}"] = x.tm.map(e["sum"] / (e["size"] + Q))
            rows.append(x)
    X = pd.concat(rows, ignore_index=True); n = len(T); M = T.merge(X[["season", "week", "tm"] + [c for c in X if c.startswith("own_")]], on=["season", "week", "tm"], how="left").merge(X[["season", "week", "tm"] + [c for c in X if c.startswith("oe")]].rename(columns={"tm": "opp"}), on=["season", "week", "opp"], how="left")
    assert len(M) == n
    for c in M.columns:
        if c.startswith("own_"): T[c] = M[c].values
        if c.startswith("oe"): T["opp_d" + c[2:]] = M[c].fillna(0.0).values
    m = T.live_k.notna(); assert np.allclose(T.own_k8[m], T.own_k[m]) and np.allclose(T.own_d16[m], T.own_d[m]) and np.allclose(T.opp_d8[m], T.opp_d[m]), "the pull rebuild is not the table's"


def place():
    """T['coldx'] = cold x (league late-outdoor mean temperature - this home team's, over its outdoor home games in Weeks 13+ of the five seasons before; at least 3 games) / 10 F"""
    g = G[(G.roof == "outdoors") & (G.week >= 13) & G.temp.notna() & G.home_score.notna()]; lag = {}; none = 0
    for S in range(2000, 2027):
        h = g[g.season.between(S - 5, S - 1)]; lg = h.temp.mean(); a = h.groupby("h").temp.agg(["mean", "size"])
        for t, r in a.iterrows():
            if r["size"] >= 3: lag[(S, t)] = (lg - r["mean"]) / 10
    v = np.array([lag.get((s, h), 0.0) for s, h in zip(T.season, T.home)]); no = np.array([(s, h) not in lag for s, h in zip(T.season, T.home)]); T["coldx"] = T.cold.values * v
    none = int(((T.cold.values == 1) & no).sum())
    assert (T.coldx.values[no] == 0).all(), "a stadium with no earlier late outdoor games must get exactly 0"
    say(f"place term: {int((T.coldx != 0).sum())} cold team-weeks carry one, {none} cold team-weeks at a stadium with fewer than 3 earlier late outdoor games get 0; by home team, fit-through-2025 view (F colder than the usual late outdoor site, x10): "
        + " ".join(f"{t}:{10 * lag[(2026, t)]:+.0f}" for t in sorted(t for (s, t) in lag if s == 2026)))


def qbflags():
    """T['green'], T['standin'] for the offense across from the D/ST (T.opp): its starter that game = most dropbacks"""
    q = pd.read_pickle(f"{LAB}/kd/games.pkl")["qb"].copy(); q["key"] = q.season * 100 + q.week; q = q.sort_values(["key", "posteam", "n"])
    car = q.groupby(["passer_player_id", "key"]).n.sum().groupby(level=0).cumsum().reset_index().rename(columns={"n": "cum"}); tot = q.groupby(["passer_player_id", "key"]).n.sum().reset_index().merge(car, on=["passer_player_id", "key"]); tot["before"] = tot.cum - tot.n
    st = q.drop_duplicates(["key", "posteam"], keep="last")[["season", "week", "key", "posteam", "passer_player_id"]].merge(tot[["passer_player_id", "key", "before"]], on=["passer_player_id", "key"])
    st["green"] = (st.before < 250).astype(float); lead = {}
    for (s, tm), d in q.groupby(["season", "posteam"]):
        d = d.sort_values("week"); c = {}
        for w, x in d.groupby("week"):
            lead[(s, w, tm)] = max(c, key=c.get) if c else None
            for pid, n in zip(x.passer_player_id, x.n): c[pid] = c.get(pid, 0) + n
    st["standin"] = [float(lead.get((s, w, t)) is not None and lead[(s, w, t)] != p) for s, w, t, p in zip(st.season, st.week, st.posteam, st.passer_player_id)]
    n = len(T); M = T.merge(st[["season", "week", "posteam", "green", "standin"]].rename(columns={"posteam": "opp"}), on=["season", "week", "opp"], how="left"); assert len(M) == n
    miss = int((M.green.isna() & T.d.notna().values).sum()); T["green"], T["standin"] = M.green.fillna(0.0).values, M.standin.fillna(0.0).values
    assert (T.loc[M.green.isna().values, ["green", "standin"]] == 0).all().all()
    s = T[T.season.between(2006, 2025) & T.d.notna()]; say(f"QB flags, 2006-2025 scored D/ST team-weeks {len(s)}: green {int(s.green.sum())} ({100 * s.green.mean():.1f}%), stand-in {int(s.standin.sum())} ({100 * s.standin.mean():.1f}%), both {int((s.green * s.standin).sum())}; played games with no passer on file (flags 0): {miss}")


def stage1(lab, D, cand, base, p, years, need):
    r = score(D, cand, base, p, years); show(f"{lab}, {min(years)}-{max(years)}", r); go = r["dp"] > 0 and r["up"] >= need and r["dq"] <= 0
    say(" " * 31 + f"stage 1: gain above 0 {'yes' if r['dp'] > 0 else 'no'}, seasons {r['up']} of {r['yrs']} (needs {need}), squared error not worse {'yes' if r['dq'] <= 0 else 'no'} -> {'goes on' if go else 'stops here; 2018 on not opened for it'}"); return go


def stage2(lab, D, cand, base, p, k, first=2004, need=15):
    a = score(D, cand, base, p, range(first, 2026), k); show(f"{lab}, {first}-2025", a, k); b = score(D, cand, base, p, range(2018, 2026), k); show(f"{lab}, 2018-2025", b, k); c = score(D, cand, base, p, [2026], 1, 15); show(f"{lab}, 2026 Weeks 3-15", c)
    i = a["lo"] > 0 and a["up"] >= need and a["dq"] <= 0 and a["mm"][0] <= a["mm"][1]; ii = b["dp"] > 0 and b["up"] >= 5 and b["dq"] <= 0; veto = c["dp"] < 0 and c["dq"] > 0
    say(" " * 31 + f"(i) pooled {'passes' if i else 'fails'}; (ii) 2018-2025 {'passes' if ii else 'fails'}; (iii) 2026 {'vetoed' if veto else 'not vetoed'} -> {'PASSES' if i and ii and not veto else 'does not pass'}"); return i and ii and not veto


def head(t): say(f"# kdst_v3 test {t}; {pd.Timestamp.now(tz='UTC'):%Y-%m-%d %H:%MZ}; rows = kdst_v2's table, Weeks 3+, standard scoring, closing lines; pairs = of two teams the same week, the one projected higher scored more; ranges by week clusters, 3,000 draws")


if __name__ == "__main__":
    mode = sys.argv[1]; head(mode.upper()); ALL = range(2004, 2027); outdoors()
    if mode == "a":
        T["k2"] = k2base(ALL); say("A. Season weights for K2 (R67 (1)); k = 3; scored 2018-2025 (8 seasons), each by a fit on earlier seasons; then 2026 Weeks 3-15")
        say(f"   weights by the fit through 2025, every season alike: {weights(T, 'k', K2)}")
        for lab, kw in (("newest 10 seasons", dict(newest=10)), ("half-life 6 seasons", dict(half=6)), ("half-life 10 seasons", dict(half=10))):
            T["c"] = walk(T, "k", K2, ALL, **kw); say(f"   {lab}: {weights(T, 'k', K2, **kw)}"); r = score(T, "c", "k2", "k", range(2018, 2026), 3); show(lab + ", 2018-2025", r, 3); v = score(T, "c", "k2", "k", [2026], 1, 15); show(lab + ", 2026 Weeks 3-15", v)
            ok = r["lo"] > 0 and r["up"] >= 6 and r["dq"] <= 0; veto = v["dp"] < 0 and v["dq"] > 0; say(" " * 31 + f"range above 0 {'yes' if r['lo'] > 0 else 'no'}, seasons {r['up']} of 8 (needs 6), squared error not worse {'yes' if r['dq'] <= 0 else 'no'}, 2026 {'vetoed' if veto else 'not vetoed'} -> {'PASSES' if ok and not veto else 'does not pass'}")
            r = score(T, "c", "k2", "k", range(2004, 2018)); show(lab + ", 2004-2017 (for the record)", r)
    elif mode == "b":
        T["k2"] = k2base(ALL); say("B. The week cold starts (R67 (2)); first 2004-2017 (14 seasons), k = 4, against Week 13"); win = []
        for w in (10, 11, 12, 14):
            T["cw"] = T.outd * (T.week >= w); T["c"] = walk(T, "k", ["dimp", "spread", "dome", "own_k", "cw"], ALL); r = score(T, "c", "k2", "k", range(2004, 2018), 4); show(f"cold from Week {w}, 2004-2017", r, 4)
            ok = r["lo"] > 0 and r["dq"] <= 0; say(" " * 31 + f"range above 0 {'yes' if r['lo'] > 0 else 'no'}, squared error not worse {'yes' if r['dq'] <= 0 else 'no'} -> {'wins' if ok else 'does not win'}"); win += [w] if ok else []
        if not win: say("No week wins on 2004-2017: Week 13 stays; 2018 on is not opened for this question.")
        for w in win:
            T["cw"] = T.outd * (T.week >= w); T["c"] = walk(T, "k", ["dimp", "spread", "dome", "own_k", "cw"], ALL); b = score(T, "c", "k2", "k", range(2018, 2026)); show(f"cold from Week {w}, 2018-2025", b); c = score(T, "c", "k2", "k", [2026], 1, 15); show(f"cold from Week {w}, 2026", c)
            say(" " * 31 + f"holds: {'yes' if b['dp'] > 0 and b['up'] >= 5 and b['dq'] <= 0 and not (c['dp'] < 0 and c['dq'] > 0) else 'no'}")
    elif mode in ("c", "d"):
        T["k2"] = k2base(ALL); go = []
        if mode == "c":
            say("C. Cold by place: K2 + cold x how much colder than the usual late outdoor site the stadium runs"); place(); T["c_place"] = walk(T, "k", K2 + ["coldx"], ALL); cands = [("cold by place", "c_place", K2 + ["coldx"])]
        else:
            say("D. Kicker pace pull (P13): 4 and 16 games against 8; k = 2"); pulls(); cands = []
            for P in (4, 16): T[f"c_p{P}"] = walk(T, "k", ["dimp", "spread", "dome", f"own_k{P}", "cold"], ALL); cands.append((f"pull {P} games", f"c_p{P}", ["dimp", "spread", "dome", f"own_k{P}", "cold"]))
        for lab, c, cols in cands:
            say(f"   {lab}: weights by the fit through 2025: {weights(T, 'k', cols)}"); go += [(lab, c)] if stage1(lab, T, c, "k2", "k", range(2004, 2018), 9) else []
        for lab, c in go: stage2(lab, T, c, "k2", "k", len(go))
    elif mode in ("e", "f"):
        first = 2000 if mode == "e" else 2002; y0 = 2004 if mode == "e" else 2006; pulls(); T["ctl"] = walk(T, "d", CTL, ALL, first=first); go = []
        say(f"{'E. D/ST pulls (P11, P12), one at a time; k = 4' if mode == 'e' else 'F. D/ST: a green or stand-in quarterback across the field'}; control = the live formula's inputs refit walk-forward (fit from {first}); live = the shipped formula")
        r = score(T, "ctl", "live_d", "d", range(y0, 2018)); show(f"control vs live, {y0}-2017", r)
        if mode == "e": cands = [(f"own pace pull {P}", ["dimp_d", f"own_d{P}", "opp_d"]) for P in (8, 32)] + [(f"opponent pull {Q}", ["dimp_d", "own_d", f"opp_d{Q}"]) for Q in (4, 16)]
        else: qbflags(); cands = [("green + stand-in QB", CTL + ["green", "standin"])]
        for i, (lab, cols) in enumerate(cands):
            T[f"c{i}"] = walk(T, "d", cols, ALL, first=first); say(f"   {lab}: weights by the fit through 2025: {weights(T, 'd', cols, first=first)}"); go += [(lab, f"c{i}")] if stage1(lab, T, f"c{i}", "ctl", "d", range(y0, 2018), 9 if mode == "e" else 8) else []
        for lab, c in go:
            a = stage2(lab + " vs control", T, c, "ctl", "d", len(go), y0, 15 if mode == "e" else 14); b = stage2(lab + " vs live", T, c, "live_d", "d", len(go), y0, 15 if mode == "e" else 14); say(" " * 31 + f"both: {'PASSES' if a and b else 'does not pass'}")
    elif mode == "h":
        T["k2"] = k2base(ALL); sc = T[T.season.between(2004, 2026) & T.k.notna() & T.k2.notna()]; assert ((sc.dome + sc.ret + sc.outd) == 1).all(), "a scored row is not exactly one of dome / retractable / outdoors"
        say("H (amendment 1). A roof is a roof: K2 with a retractable-roof stadium counted; k = 2; passes on 2004-2017 and 2026 together; 2018-2025 is where the idea was found (G), printed for the record only")
        say("   scored kicker team-weeks under a retractable roof: " + ", ".join(f"{a}-{b} {int(sc[sc.season.between(a, b) & (sc.week <= (15 if a == 2026 else 18))].ret.sum())} of {len(sc[sc.season.between(a, b) & (sc.week <= (15 if a == 2026 else 18))])}" for a, b in ((2004, 2017), (2018, 2025), (2026, 2026))))
        Z = T.copy(); Z["indoor"] = Z.dome; z = walk(Z, "k", ["dimp", "spread", "indoor", "own_k", "cold"], ALL); m = z.notna(); assert np.allclose(z[m], T.k2[m]), "H1 with the retractable roofs zeroed is not K2"
        for lab, cols in (("H1 indoor = dome or retractable", ["dimp", "spread", "indoor", "own_k", "cold"]), ("H2 retractable its own input", ["dimp", "spread", "dome", "ret", "own_k", "cold"])):
            T["c"] = walk(T, "k", cols, ALL); say(f"   {lab}: weights by the fit through 2025: {weights(T, 'k', cols)}"); a = score(T, "c", "k2", "k", range(2004, 2018), 2); show(lab + ", 2004-2017", a, 2); c = score(T, "c", "k2", "k", [2026], 2, 15); show(lab + ", 2026 Weeks 3-15", c, 2)
            b = score(T, "c", "k2", "k", range(2018, 2026), 2); show(lab + ", 2018-2025 (for the record)", b, 2); p = score(T, "c", "k2", "k", range(2004, 2026), 2); show(lab + ", 2004-2025 (for the record)", p, 2)
            one = a["dp"] > 0 and a["up"] >= 9 and a["dq"] <= 0; two = c["dp"] > 0 and c["dq"] <= 0
            say(" " * 31 + f"(1) 2004-2017: gain above 0 {'yes' if a['dp'] > 0 else 'no'}, seasons {a['up']} of 14 (needs 9), squared error not worse {'yes' if a['dq'] <= 0 else 'no'}; (2) 2026: gain above 0 {'yes' if c['dp'] > 0 else 'no'}, squared error not worse {'yes' if c['dq'] <= 0 else 'no'} -> {'PASSES (chosen after looking)' if one and two else 'does not pass'}")
            r = T[T.season.between(2004, 2026) & T.k.notna() & T.c.notna() & (T.ret == 1)]; say(" " * 31 + "under a retractable roof, actual minus projected: " + ", ".join(f"{x}-{y} K2 {(g.k - g.k2).mean():+.2f} this form {(g.k - g.c).mean():+.2f} (n {len(g)})" for (x, y) in ((2004, 2017), (2018, 2025), (2026, 2026)) for g in [r[r.season.between(x, y) & (r.week <= (15 if x == 2026 else 18))]]))
    elif mode == "calib":
        T["k2"] = k2base(ALL); say("Calibration (report only): by fifths of the projection above the league average; slope = actual on projected, least squares (1.00 = a projected point is a point)")
        for nm, c, p in (("Kickers, K2 walk-forward", "k2", "k"), ("D/ST, the live formula", "live_d", "d")):
            for lab, ys in (("2004-2017", range(2004, 2018)), ("2018-2025", range(2018, 2026)), ("2026 Weeks 3-15", [2026])):
                d = T[T.season.isin(list(ys)) & (T.week <= (15 if lab[:4] == "2026" else 18)) & T[p].notna() & T[c].notna()]; x, y = (d[c] - d[f"lg_{p}"]).values, (d[p] - d[f"lg_{p}"]).values; b = np.polyfit(x, y, 1)
                wk = d.season.values * 100 + d.week.values; rng = np.random.default_rng(1); u = np.unique(wk); ix = {k: np.where(wk == k)[0] for k in u}; bs = []
                for _ in range(1000): j = np.concatenate([ix[k] for k in rng.choice(u, len(u))]); bs.append(np.polyfit(x[j], y[j], 1)[0])
                q = pd.qcut(x, 5, labels=False, duplicates="drop"); say(f"{nm}, {lab}: n {len(d)}, slope {b[0]:.2f} [{np.percentile(bs, 2.5):.2f}, {np.percentile(bs, 97.5):.2f}], mean projected {x.mean():+.2f} vs actual {y.mean():+.2f} | fifths (projected -> actual): " + "  ".join(f"{x[q == i].mean():+.2f} -> {y[q == i].mean():+.2f}" for i in range(5)))
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True); open(os.path.join(HERE, "out", f"{mode}.txt"), "w").write("\n".join(OUT) + "\n")
