// Weekly trade-card log (Lab 61 R43; spec in scripts/backtests/lab61/PLAN.md, "R43 logging spec" and its amendment, both
// filed before any trade was logged). For each built-in league, page_log.mjs calls logCards() once the page has loaded that
// league. It records the "Would you take it?" card's call, for both teams, on every completed two-team trade of the
// league's last CARD_DAYS days, so the card's weights can be graded against what the traded assets' values did 6 and 12
// months later (first grade June 2027). Nothing on the page changes: the card is read in its dry mode (as the Trade
// Finder reads it), and every piece of page state touched for a trade is put back before the next one.
// Each record keeps the raw inputs behind the card's points, so card_replay.mjs can recompute a side's score exactly
// under other weights (the grade's question).
//
// Privacy (CLAUDE.md): no league ids or names, team names, usernames, roster numbers, owner flag, card text or Sleeper
// transaction id is written. A trade is known by the trade log's one-way code (crawl_trades.py's tid(), the same hash), so
// the grader can drop repeats and join data/trades.
import crypto from 'crypto';

// 14 days (NUMBERS.md N101; Gemini's audit, Dec 13): the log runs weekly, so one missed or late run still loses no
// trade. A trade inside two runs' windows is logged twice; the grader keeps each code's earliest record (PLAN.md amendment).
export const CARD_DAYS = 14;
// 45 seconds (a timeout, so plumbing, not a NUMBERS.md row): the longest the log waits, per league, for the data files the card reads that load on
// their own (READY below). A file that has finished loading but didn't take (a stale depth chart, a failed fetch) counts as
// settled after 1.5 seconds, so the wait runs out only if a file never answers. Each league's entry records what was there.
export const READY_MS = 45000;

// crawl_trades.py's tid(): "h" + the first 15 hex characters of sha-256("dtc-trade-log:" + transaction id)
export const tradeCode = x => { x = String(x); return x.length === 16 && x[0] === 'h' ? x : 'h' + crypto.createHash('sha256').update('dtc-trade-log:' + x).digest('hex').slice(0, 15); };

export const CARD_FIELDS = {
  trade: ['code', 't (unix seconds)', 'teams (true = both teams found, so the card read timelines, lineups and fit)', 'undone (players moved back to undo the trade)',
    'raw: maxT (the bigger side\'s value) / srcVal (each source\'s edge for side A, %) / nSrc (sources that vote) / mixed (KTC and FantasyCalc split sharply) / depthC (league-depth factor) / ctx (team context read)', 'A', 'B'],
  side: ['got: [[kind, id, slot, ktc, fc, blend]]', 'call', 'score', 'score0 (before a cap)', 'capped', 'type (Contender / Retool / Rebuild key)', 'cats (points by category)',
    'reads: market % / hold % / now % (this season) / hit (expected hits received minus sent)',
    'raw: v (value edge %) / f (2-year change %) / cons [win, lose, fair] / now (this season %) / lsc (its scale) / hurt (incoming out long-term) / fit [fixes, opens] / cut (value cut; 0 when only players with no trade value go, from Dec 24 2026, when a player sent from IR or taxi also stopped counting as an opened spot) / fa (free-agent value) / bench (incoming not starting) / far (2028+ pick value net) / dn (players in minus out) / old (aging share) / young (contender flag); see card_replay.mjs'],
  asset: 'kind "p" = player (id = Sleeper id), "k" = pick (id = season.round; slot 0 when the pick has no slot yet)',
  settings: 'src (value source), w (blend weight), fair (fair range %), adjAuto, adj (each source\'s value adjustment)',
  ready: 'which of the card\'s self-loading data were there: y2, models, ages (the sell table and next-year odds; not the card\'s points), pickOdds, depth, redraft, matchups; scaleWeeks (weeks of scores behind the This season scale, 0 = the starter-count fallback); waited (ms)'
};

// In the page: whether the data the card reads, that loads on its own, is there (f), and whether every file has either
// loaded or finished answering (settled). The matchups load when asked (playoffData()), so asking starts them.
const READY = `(() => {
  const done = re => performance.getEntriesByType('resource').filter(e => re.test(e.name) && e.responseEnd > 0 && performance.now() - e.responseEnd > 1500).length;
  let mu = false; try { mu = !!playoffData() && !PLAYOFF.loading; } catch (e) { /* not ready */ }
  // scaleWeeks: the weeks of scores the This season scale used (lineupScale), 0 when it fell back to the starter count. The
  // page turns a failed matchup fetch into an empty week, so matchups can be there with no scores in them (Gemini, Dec 13)
  let sw = null; try { sw = lineupScale().weeks || 0; } catch (e) { /* not ready */ }
  const f = { y2: Y2IDX.rev > 0, models: Object.keys(MODEL).length === 4, ages: !!AGE_R, pickOdds: !!PICK_ODDS_META, depth: !!DEPTH, redraft: HAS_RDV(), matchups: mu, scaleWeeks: sw };
  const settled = (f.y2 || done(/rookie-y2\\.json|two\\/rookies\\.json/) > 0) && (f.models || done(/(predraft-|two\\/)(wr|rb|te|qb)\\.json/) >= 4) && (f.ages || done(/age-curves\\.json/) > 0)
    && (f.pickOdds || done(/pick-odds\\.json/) > 0) && (f.depth || done(/\\/depth\\.json/) > 0) && f.matchups;
  return { f, settled };
})()`;

// In the page: put two teams' rosters back as before a trade, and return how many players moved back and a restore().
// got0 / got1: the players team k0 / k1 received. Each team's players minus what it received, plus what it sent (set logic,
// so a roster that already shows the trade undone is left as it is). Ownership (OWN), the IR and taxi lists (res / tx) and
// the active and IR counts (nAct / nRes, which the card's open roster spots read) move with the players: a moved player
// keeps the IR or taxi status he has now on the team holding him (the sender's status before the trade isn't kept anywhere).
// Roster-keyed caches the card can read are cleared now and on restore.
function undoTrade(k0, k1, got0, got1) {
  const has = (o, id) => Object.prototype.hasOwnProperty.call(o, id);
  const keep = [k0, k1].map(k => ({ k, ids: T[k].ids, res: T[k].res, tx: T[k].tx, nAct: T[k].nAct, nRes: T[k].nRes }));
  const own = new Map([...got0, ...got1].map(id => [id, has(OWN, id) ? OWN[id] : undefined]));
  const statusOf = id => { for (const k of [k0, k1]) { if ((T[k].res || []).includes(id)) return 'res'; if ((T[k].tx || []).includes(id)) return 'tx'; } return null; };
  const st0 = new Map([...got0, ...got1].map(id => [id, statusOf(id)]));
  const clearCaches = () => { ARCH_CACHE = {}; TS_CACHE.clear(); REP_CACHE.clear(); Object.keys(FA_CACHE).forEach(k => { delete FA_CACHE[k]; }); };
  const restore = () => {
    keep.forEach(q => { const t = T[q.k]; t.ids = q.ids; t.res = q.res; t.tx = q.tx; t.nAct = q.nAct; t.nRes = q.nRes; });
    own.forEach((o, id) => { if (o === undefined) delete OWN[id]; else OWN[id] = o; });
    clearCaches();
  };
  let undone = 0;
  try {
    [[k0, got0, got1], [k1, got1, got0]].forEach(([k, recv, sent]) => {
      const t = T[k], ids = t.ids || [], res0 = t.res || [], tx0 = t.tx || [];
      const removed = recv.filter(id => ids.includes(id)), added = sent.filter(id => !ids.includes(id));
      const active = id => !res0.includes(id) && !tx0.includes(id);   // on this team now, not in an IR or taxi spot
      undone += added.length;
      t.ids = [...new Set(ids.filter(id => !recv.includes(id)).concat(sent))];
      t.res = res0.filter(id => !recv.includes(id)).concat(added.filter(id => st0.get(id) === 'res'));
      t.tx = tx0.filter(id => !recv.includes(id)).concat(added.filter(id => st0.get(id) === 'tx'));
      if (t.nAct != null) t.nAct += added.filter(id => !st0.get(id)).length - removed.filter(active).length;
      if (t.nRes != null) t.nRes += added.filter(id => st0.get(id) === 'res').length - removed.filter(id => res0.includes(id)).length;
    });
    got1.forEach(id => { OWN[id] = k0; }); got0.forEach(id => { OWN[id] = k1; });
    clearCaches();
  } catch (e) { restore(); throw e; }   // never leave a half-undone roster
  return { undone, restore };
}

// Runs inside the page (through the site checks' hook, so the page's own functions and state are in scope).
// sinceMs: trades completed before this are counted as old and skipped. undo: undoTrade above (passed in, since this
// function is sent to the page as text).
function cardsInPage(sinceMs, undo) {
  const out = { trades: [], skipped: { old: 0, multi: 0, unvalued: 0, team: 0, error: 0 },
    settings: { src: st.src, w: st.w, fair: st.fair, adjAuto: !!st.adjAuto, adj: Object.fromEntries(['ktc', 'fc', 'blend'].map(m => { try { return [m, srcAdj(m)]; } catch (e) { return [m, null]; } })) } };
  const r1 = n => n == null || !isFinite(n) ? null : Math.round(n * 10) / 10, r2 = n => n == null || !isFinite(n) ? null : Math.round(n * 100) / 100;
  const r4 = n => typeof n === 'boolean' ? n : n == null || !isFinite(n) ? null : Math.round(n * 1e4) / 1e4;   // raw inputs: enough digits to replay
  const rObj = o => Object.fromEntries(Object.entries(o || {}).map(([k, v]) => [k, Array.isArray(v) ? v.map(r4) : v && typeof v === 'object' ? rObj(v) : r4(v)]));
  const K = modeValues('ktc').vals, F = modeValues('fc').vals, B = modeValues('blend').vals;
  const asset = id => { const p = P[id]; return p.pick ? ['k', `${p.year}.${p.rd}`, p.slot || 0, Math.round(K[id] || 0), Math.round(F[id] || 0), Math.round(B[id] || 0)]
    : ['p', String(p.sid || p.sleeperId || ''), 0, Math.round(K[id] || 0), Math.round(F[id] || 0), Math.round(B[id] || 0)]; };
  const keep = { A: st.A, B: st.B, tA: st.tA, tB: st.tB, arch: TAKE_ARCH };
  for (const t of TRADE_HISTORY || []) {
    if ((t.status_updated || t.created || 0) < sinceMs) { out.skipped.old++; continue; }
    let g; try { g = gradeTrade(t); } catch (e) { out.skipped.error++; continue; }
    if (!g || g.sides.length !== 2) { out.skipped.multi++; continue; }
    if (g.incomplete) { out.skipped.unvalued++; continue; }
    const k0 = g.sides[0].key, k1 = g.sides[1].key;
    if (!k0 || !k1 || k0 === k1 || !T[k0] || !T[k1]) { out.skipped.team++; continue; }
    // the trade history's "open in calculator": side A is the first team and sends what the second team received
    const asItems = sd => sd.got.filter(a => a.id != null).map(a => ({ id: a.id, via: '' }));
    const players = sd => sd.got.filter(a => a.id != null && P[a.id] && !P[a.id].pick).map(a => a.id);
    let u = null;
    try {
      u = undo(k0, k1, players(g.sides[0]), players(g.sides[1]));   // the rosters as before the trade
      TAKE_ARCH = null;
      st.tA = k0; st.tB = k1; st.A = asItems(g.sides[1]); st.B = asItems(g.sides[0]);
      const teams = !calcOwnMismatch().length;
      // the card's own call, as the Trade Finder's ideaCard gets it
      const ev = evalIds(st.A.map(x => x.id), st.B.map(x => x.id), st.src);
      const r = renderTradeTake(T[k0].n, T[k1].n, ev.gradeA ?? ev.effA, ev.gradeB ?? ev.effB, true);
      if (!r) { out.skipped.error++; continue; }
      const hit = (recv, send) => { const a = sideModelStats(recv), b = sideModelStats(send); return a.yN || b.yN ? r2(a.yHits - b.yHits) : null; };
      const side = (x, recv, send, gotIds) => ({ got: gotIds.map(asset), call: r.take[x].call[0], score: r2(r.take[x].score), score0: r2(r.take[x].score0), capped: !!r.take[x].capped,
        type: r.take[x].arch && r.take[x].arch.archetype, cats: Object.fromEntries(Object.entries(r.take[x].byCat || {}).map(([c, v]) => [c, r2(v)])),
        reads: { market: r1(r.val[x]), hold: r1(r.fut[x]), now: r1(r.nowP[x]), hit: hit(recv, send) }, raw: rObj(r.take[x].raw) });
      out.trades.push({ txid: t.transaction_id, t: Math.round((t.status_updated || t.created || 0) / 1000), teams, undone: u.undone, raw: rObj(r.raw),
        A: side('A', st.B, st.A, st.B.map(x => x.id)), B: side('B', st.A, st.B, st.A.map(x => x.id)) });
    } catch (e) { out.skipped.error++; }
    finally {   // put every piece of page state back
      if (u) u.restore();
      st.A = keep.A; st.B = keep.B; st.tA = keep.tA; st.tB = keep.tB; TAKE_ARCH = keep.arch;
    }
  }
  return out;
}

// (Dec 24) The built-in leagues' IDs are last season's from the day a league renews, and every trade after that is in the
// new league: a log still reading the old one misses the whole winter, and it only looks back CARD_DAYS. The page finds the
// new league itself once the old season is complete (renewAsk, index.html 8A), so the log moves over the way its button does.
// Returns null when there's nothing to move to (not renewed, or Sleeper didn't say within MOVE_MS), true once the new league
// is up, false if it didn't load. Nothing is saved: the log sets the built-in list again before every league.
export const MOVE_MS = 10000;   // plumbing, not a NUMBERS.md row
export async function moveOver(ev, until) {
  const id = JSON.stringify(await ev('activeLeague.id'));
  if (await ev('activeLeague.status') !== 'complete' || !(await until(`!!RENEW.by[${id}]`, MOVE_MS))) return null;
  await ev(`(renewSwitch(${id}), 1)`);
  return until(`activeLeague.id !== ${id} && TEAMS_LID === activeLeague.id && owners.length > 0`, 60000);
}

// ev(expr) evaluates in the page; until(expr, ms) waits for it to be true. Returns this league's cards entry.
export async function logCards(ev, until, now = Date.now(), readyMs = READY_MS) {
  // the card's self-loading data first (February to August nothing earlier in the run waits for them)
  const t0 = Date.now();
  await until(`${READY}.settled`, readyMs);
  const ready = { ...JSON.parse(await ev(`JSON.stringify(${READY}.f)`)), waited: Date.now() - t0 };
  await ev('(loadTradeHistory(), true)');
  if (!(await until('Array.isArray(TRADE_HISTORY) && !TRADE_HISTORY_LOADING', 90000))) return { days: CARD_DAYS, ready, error: 'trade history did not load' };
  const res = JSON.parse(await ev(`JSON.stringify((${cardsInPage.toString()})(${now - CARD_DAYS * 864e5}, ${undoTrade.toString()}))`));
  // the trade log's one-way code replaces Sleeper's transaction id before anything is returned
  res.trades.forEach(x => { x.code = tradeCode(x.txid); delete x.txid; });
  res.trades = res.trades.map(({ code, ...rest }) => ({ code, ...rest }));
  return { days: CARD_DAYS, ready, ...res };
}

// for the self-test: the page-side undo, as text
export const UNDO_SRC = undoTrade.toString();
