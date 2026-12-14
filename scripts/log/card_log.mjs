// Weekly trade-card log (Lab 61 R43; spec in scripts/backtests/lab61/PLAN.md, "R43 logging spec", filed before any trade
// was logged). For each built-in league, page_log.mjs calls logCards() once the page has loaded that league. It records the
// "Would you take it?" card's call, for both teams, on every completed two-team trade of the league's last CARD_DAYS days,
// so the card's weights can be graded against what the traded assets' values did 6 and 12 months later (first grade June
// 2027). Nothing on the page changes: the card is read in its dry mode (as the Trade Finder reads it), and every piece of
// page state touched for a trade is put back before the next one.
//
// Privacy (CLAUDE.md): no league ids or names, team names, usernames, roster numbers, owner flag, card text or Sleeper
// transaction id is written. A trade is known by the trade log's one-way code (crawl_trades.py's tid(), the same hash), so
// the grader can drop repeats and join data/trades.
import crypto from 'crypto';

// 8 days: the log runs weekly; one day of overlap covers a late run, and repeats are dropped by code (PLAN.md R43 spec)
export const CARD_DAYS = 8;

// crawl_trades.py's tid(): "h" + the first 15 hex characters of sha-256("dtc-trade-log:" + transaction id)
export const tradeCode = x => { x = String(x); return x.length === 16 && x[0] === 'h' ? x : 'h' + crypto.createHash('sha256').update('dtc-trade-log:' + x).digest('hex').slice(0, 15); };

export const CARD_FIELDS = {
  trade: ['code', 't (unix seconds)', 'teams (true = both teams found, so the card read timelines, lineups and fit)', 'undone (players moved back to undo the trade)', 'A', 'B'],
  side: ['got: [[kind, id, slot, ktc, fc, blend]]', 'call', 'score', 'score0 (before a cap)', 'capped', 'type (Contender / Retool / Rebuild key)', 'cats (points by category)',
    'reads: market % / hold % / now % (this season) / hit (expected hits received minus sent)'],
  asset: 'kind "p" = player (id = Sleeper id), "k" = pick (id = season.round; slot 0 when the pick has no slot yet)'
};

// Runs inside the page (through the site checks' hook, so the page's own functions and state are in scope).
// sinceMs: trades completed before this are counted as old and skipped.
function cardsInPage(sinceMs) {
  const out = { trades: [], skipped: { old: 0, multi: 0, unvalued: 0, team: 0, error: 0 }, settings: { src: st.src, w: st.w, fair: st.fair, adjAuto: !!st.adjAuto } };
  const r1 = n => n == null || !isFinite(n) ? null : Math.round(n * 10) / 10, r2 = n => n == null || !isFinite(n) ? null : Math.round(n * 100) / 100;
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
    const got0 = players(g.sides[0]), got1 = players(g.sides[1]);
    const ids0 = T[k0].ids, ids1 = T[k1].ids, own = new Map([...got0, ...got1].map(id => [id, Object.prototype.hasOwnProperty.call(OWN, id) ? OWN[id] : undefined]));
    try {
      // the rosters and ownership as before the trade: each team's players minus what it received, plus what it sent
      // (set logic, so a roster that already shows the trade undone is left as it is)
      T[k0].ids = [...new Set(ids0.filter(id => !got0.includes(id)).concat(got1))];
      T[k1].ids = [...new Set(ids1.filter(id => !got1.includes(id)).concat(got0))];
      const undone = T[k0].ids.filter(id => !ids0.includes(id)).length + T[k1].ids.filter(id => !ids1.includes(id)).length;
      got1.forEach(id => { OWN[id] = k0; }); got0.forEach(id => { OWN[id] = k1; });
      ARCH_CACHE = {}; TAKE_ARCH = null;   // team types are cached per render; the rosters just changed
      st.tA = k0; st.tB = k1; st.A = asItems(g.sides[1]); st.B = asItems(g.sides[0]);
      const teams = !calcOwnMismatch().length;
      // the card's own call, as the Trade Finder's ideaCard gets it
      const ev = evalIds(st.A.map(x => x.id), st.B.map(x => x.id), st.src);
      const r = renderTradeTake(T[k0].n, T[k1].n, ev.gradeA ?? ev.effA, ev.gradeB ?? ev.effB, true);
      if (!r) { out.skipped.error++; continue; }
      const hit = (recv, send) => { const a = sideModelStats(recv), b = sideModelStats(send); return a.yN || b.yN ? r2(a.yHits - b.yHits) : null; };
      const side = (x, recv, send, gotIds) => ({ got: gotIds.map(asset), call: r.take[x].call[0], score: r2(r.take[x].score), score0: r2(r.take[x].score0), capped: !!r.take[x].capped,
        type: r.take[x].arch && r.take[x].arch.archetype, cats: Object.fromEntries(Object.entries(r.take[x].byCat || {}).map(([c, v]) => [c, r2(v)])),
        reads: { market: r1(r.val[x]), hold: r1(r.fut[x]), now: r1(r.nowP[x]), hit: hit(recv, send) } });
      out.trades.push({ txid: t.transaction_id, t: Math.round((t.status_updated || t.created || 0) / 1000), teams, undone,
        A: side('A', st.B, st.A, st.B.map(x => x.id)), B: side('B', st.A, st.B, st.A.map(x => x.id)) });
    } catch (e) { out.skipped.error++; }
    finally {   // put every piece of page state back
      T[k0].ids = ids0; T[k1].ids = ids1;
      own.forEach((o, id) => { if (o === undefined) delete OWN[id]; else OWN[id] = o; });
      st.A = keep.A; st.B = keep.B; st.tA = keep.tA; st.tB = keep.tB; TAKE_ARCH = keep.arch; ARCH_CACHE = {};
    }
  }
  return out;
}

// ev(expr) evaluates in the page; until(expr, ms) waits for it to be true. Returns this league's cards entry.
export async function logCards(ev, until, now = Date.now()) {
  await ev('(loadTradeHistory(), true)');
  if (!(await until('Array.isArray(TRADE_HISTORY) && !TRADE_HISTORY_LOADING', 90000))) return { days: CARD_DAYS, error: 'trade history did not load' };
  const res = JSON.parse(await ev(`JSON.stringify((${cardsInPage.toString()})(${now - CARD_DAYS * 864e5}))`));
  // the trade log's one-way code replaces Sleeper's transaction id before anything is returned
  res.trades.forEach(x => { x.code = tradeCode(x.txid); delete x.txid; });
  res.trades = res.trades.map(({ code, ...rest }) => ({ code, ...rest }));
  return { days: CARD_DAYS, ...res };
}
