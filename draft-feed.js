// The NFL draft as it happens, read off Wikipedia's page for it. Dec 30 2026, owner: "I'd need prospect information immediately". One reader for prospects.html and draft-board.html (load draft-picks.js first).
// Why Wikipedia: ESPN's terms don't allow a program to read its feed, and Wikipedia's do (CC BY-SA, credited on the page). On April 25 2026 its page kept in step with Rounds 4 to 6 (no holes to #207), fell behind in
// Rounds 6 and 7 with holes up to 15 picks deep and once 31 minutes without an edit, and had all 257 at 6:07 pm Central; 79 of our 80 picks read the same (the other: a fullback there, a tight end here).
// So it is never the only way in: a pick typed on Prospects counts ahead of it, and so does the draft file.
// Kept in this browser as { season, rev, ts (when that version was saved there), got (last asked), moved (when a pick last came in), rows: [[pick, round, name, position]], cut (a row on the page is broken), most (the most rows it has had), off }. Times, limits: NUMBERS.md N292.
window.draftFeed = (() => {
  const KEY = 'dtc_draft_feed_v1', LOCK = 'dtc_draft_feed_ask', DP = window.draftPicks, nn = DP.nn, API = 'https://en.wikipedia.org/w/api.php?action=query&prop=revisions&format=json&formatversion=2&origin=*&maxlag=5&redirects=1';
  // from half an hour before the first pick until four days after the last: outside that nothing is asked
  const DRAFTS = { 2027: { title: '2027 NFL draft', from: Date.UTC(2027, 3, 29, 23, 30), to: Date.UTC(2027, 4, 5, 5), says: 'the evening of Thursday, April 29' } };
  const EVERY = 6e4, WAIT = 2e4, BACK = 5 * 6e4, DONE = 15 * 6e4, STALE = 15 * 6e4, AHEAD = 40, LOST = 3, LEAST = 250;      // a minute between asks; 20 seconds for an answer; five minutes after a refusal (one try, not newlook.js's three: `once`); 15 once every pick is in, for corrections; quiet this long is said; a pick this far past the last unbroken one isn't believed; a version that loses more than this many is not taken; the fewest rows a whole draft has (NUMBERS N292)
  const plain = s => { let t = String(s || ''), u; while ((u = t.replace(/\{\{[^{}]*\}\}/g, '')) !== t) t = u; return t; };      // without the templates in it: a note after a number has numbers of its own
  const bare = s => plain(s).replace(/<(sup|small)\b[^>]*>[\s\S]*?<\/\1>/gi, '').replace(/\[\[(?:[^\]|]*\|)?([^\]]*)\]\]/g, '$1').replace(/'{2,}/g, '').replace(/<[^>]*>/g, '').replace(/&nbsp;/g, ' ').replace(/\s+/g, ' ').trim();
  // every pick on the page, in a row of its own there: {{NFLDraft-row |round=1 |picknum=1 |team=… |first=… |last=… |position=QB …}}. A pick to come has its row with no name yet
  function parse(text) {
    const t = String(text || '').replace(/<!--[\s\S]*?-->/g, '').replace(/<ref\b[^>]*\/>/gi, '').replace(/<ref\b[^>]*>[\s\S]*?<\/ref>/gi, ''), out = new Map(), re = /\{\{\s*NFL ?Draft-row\b/gi; let m, cut = 0;
    while ((m = re.exec(t))) {
      let i = m.index + m[0].length, d = 1, s = 0, cur = ''; const parts = [];
      while (i < t.length && d) { const two = t.slice(i, i + 2);
        if (two === '{{' || two === '}}' || two === '[[' || two === ']]') { if (two === '{{') d++; else if (two === '}}') d--; else s += two === '[[' ? 1 : -1; if (d) cur += two; i += 2; }
        else if (t[i] === '|' && d === 1 && s <= 0) { parts.push(cur); cur = ''; i++; } else cur += t[i++]; }
      if (d) { if (++cut > 9) break; continue; } parts.push(cur);      // (Dec 30, Fable) a row that never closes, the one being filled in most likely: left out, the ones after it still read, and the page doesn't count as whole
      const f = {}; parts.forEach(p => { const k = p.indexOf('='); if (k > 0) f[p.slice(0, k).trim().toLowerCase()] = bare(p.slice(k + 1)); });
      const n = Number((String(f.picknum || '').match(/\d+/g) || []).pop()), rd = Number((String(f.round || '').match(/\d+/) || [])[0]) || null;
      if (Number.isInteger(n) && n >= 1 && n <= DP.LAST) out.set(n, out.has(n) && !(f.first || f.last) ? out.get(n) : [n, rd, [f.first, f.last].filter(Boolean).join(' ').slice(0, 60), String(f.position || '').toUpperCase().slice(0, 12)]);
    }
    return Object.assign([...out.values()].sort((a, b) => a[0] - b[0]), { cut });
  }
  // how far it is: { run (every pick up to here has a name), top, total (rows on the page), whole (all of them named, none broken, and no fewer than it has had: most), rd (the round of the last unbroken pick), next (the round of the first one missing) }
  function reach(all, cut = all.cut, most = 0) { let run = 0; const has = new Map(all.filter(r => r[2]).map(r => [r[0], r])); while (has.has(run + 1)) run++; const next = all.find(r => r[0] === run + 1); return { run, top: Math.max(0, ...has.keys()), total: all.length, whole: all.length >= LEAST && run === all.length && !cut && all.length >= most, rd: run ? has.get(run)[1] : null, next: next ? next[1] : null }; }
  const store = { get: k => { try { return JSON.parse(localStorage.getItem(k) || 'null'); } catch (e) { return null; } }, set: (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); return true; } catch (e) { return false; } } };
  let MEM = null, LAST = 0;      // a browser that won't save still has the list, and when it last asked, while the page is open
  const lastAsk = now => { const t = Math.max(Number(store.get(LOCK)) || 0, LAST); return t > now + BACK ? 0 : t; }, asked = t => { LAST = t; store.set(LOCK, t); };
  function read(season) {
    const o = store.get(KEY) || MEM; if (!o || typeof o !== 'object' || Number(o.season) !== season) return null;
    const rows = (Array.isArray(o.rows) ? o.rows : []).filter(r => Array.isArray(r) && Number.isInteger(r[0]) && r[0] >= 1 && r[0] <= DP.LAST && typeof r[2] === 'string' && typeof r[3] === 'string');
    const R = reach(rows, o.cut, Number(o.most) || 0); return { ...o, season, off: !!o.off, all: rows, rows: rows.filter(r => r[2] && r[0] <= R.run + AHEAD), ...R };
  }
  const save = o => { const { season, rev, ts, got, moved, off, err, cut, most } = o; MEM = { season, rev, ts, got, moved, cut: cut ? 1 : 0, most: Number(most) || 0, off: off ? 1 : 0, err: err || '', rows: o.all || [] }; if (!store.set(KEY, MEM)) { try { localStorage.removeItem(KEY); } catch (e) { /* read() goes by MEM */ } } };
  // a new version against the one held: taken unless it lost picks (somebody blanked the page, or part of it); a different name at a pick is a correction and is taken. (Dec 30, Fable) One, two or three names gone, and
  // nowhere else on the page: they stay as they were, or one blanked at #9 would put everybody past #49 back to "still there". When a pick came in: the version's own time, or ours when we've been asking all along (this
  // device's clock can be off by more than the wait that is said)
  function take(old, rows, meta) {
    const o = old || { all: [] }, was = o.all.filter(r => r[2]).length, now = rows.filter(r => r[2]).length;
    if (now < was - LOST) return { ...o, ...meta, err: 'less' }; if (!rows.length) return { ...o, ...meta, err: 'none' };
    const at = new Map(rows.map(r => [r[0], r])), names = new Set(rows.map(r => nn(r[2]))); o.all.forEach(r => { if (r[2] && !(at.get(r[0]) || [])[2] && !names.has(nn(r[2]))) at.set(r[0], r); });
    return { ...o, ...meta, all: [...at.values()].sort((a, b) => a[0] - b[0]), cut: rows.cut ? 1 : 0, most: Math.max(Number(o.most) || 0, rows.length), err: '', moved: now > was || !o.moved ? (o.got && meta.got - o.got < 3 * EVERY ? meta.got : meta.ts || meta.got) : o.moved };
  }
  // its picks as the draft file has them ({ 'name|WR': { pick, rd } }), and the ones at our four positions who are nobody on the lists. men: [{ pos, k (his name as `as` has it) }]. Where it has another position for a name
  // that is there once (a fullback who's a tight end here), that's him, but never a defender or a lineman with the same name
  function match(feed, men, as = nn) {
    const by = new Map(), picks = {}, lost = [], OURS = { QB: 'QB', RB: 'RB', HB: 'RB', FB: 'RB', WR: 'WR', TE: 'TE', ATH: '' }; men.forEach(m => { if (!by.has(m.k)) by.set(m.k, new Set()); by.get(m.k).add(m.pos); });
    if (feed && !feed.off) feed.rows.forEach(([n, rd, name, pos]) => {
      const L = String(pos).split(/[^A-Z]+/).filter(p => p in OURS); if (!L.length) return; const k = as(name), at = by.get(k), p = L.map(x => OURS[x]).filter(Boolean), hit = at && (p.find(x => at.has(x)) || (at.size === 1 ? [...at][0] : null)), q = hit || p[0];
      if (!hit) lost.push([n, name, pos]); if (q && k && !picks[`${k}|${q}`]) picks[`${k}|${q}`] = { pick: n, rd };
    });
    return { picks, lost };
  }
  // ask: the version's number first (a few hundred bytes), the page itself only when that has changed. Both pages of the site share one clock
  let timer = null, wait = 0, busy = false;
  async function ask(season, now = Date.now()) {
    const D = DRAFTS[season], old = read(season); if (!D || busy || now < D.from || now > D.to || (old && old.off) || now < wait || document.hidden) return false;
    if (now - lastAsk(now) < (old && old.whole ? DONE : EVERY) - 5e3) return false; busy = true; asked(now);
    try {
      const get = async p => { const c = new AbortController(), t = setTimeout(() => c.abort(), WAIT), r = await fetch(`${API}&titles=${encodeURIComponent(D.title)}&${p}`, { cache: 'no-store', once: true, signal: c.signal }); if (!r.ok) { clearTimeout(t); throw new Error(r.status); } const j = await r.json(); clearTimeout(t); if (j && j.error && j.error.code === 'maxlag') throw Object.assign(new Error('lag'), { soon: true }); const v = j && j.query && j.query.pages && j.query.pages[0] && j.query.pages[0].revisions && j.query.pages[0].revisions[0]; if (!v) throw new Error('no page'); return v; };
      const v = await get('rvprop=ids%7Ctimestamp'), base = read(season);
      if (base && base.rev === v.revid) save({ ...base, got: now, err: base.err === 'net' ? '' : base.err });
      else { const w = await get('rvprop=ids%7Ctimestamp%7Ccontent&rvslots=main'), txt = w.slots && w.slots.main && w.slots.main.content, cur = read(season); if (!(cur && cur.off)) save(take(cur, parse(txt), { season, rev: w.revid, ts: Date.parse(w.timestamp) || now, got: now })); }
      wait = 0; return true;
    } catch (e) { if (!e.soon) { wait = now + BACK; asked(now + BACK - EVERY); } if (!e.soon) { const o = read(season) || { season, all: [] }; save({ ...o, season, err: 'net' }); } return true; } finally { busy = false; }
  }
  // a refusal is told to the other pages through the same clock, so they wait too; Wikipedia's own servers a few seconds behind each other (maxlag) is no refusal: a minute later is fine. cb: after every ask. The other page hears of it from the browser's own storage event
  function watch(season, cb) { if (timer || !DRAFTS[season]) return; const go = () => ask(season).then(y => { if (y) cb(); }); timer = setInterval(go, 1e4); document.addEventListener('visibilitychange', go); go(); }
  const turn = (season, on) => { const o = read(season) || { season, all: [] }; wait = 0; asked(0); save({ ...o, season, off: !on }); };
  // in words, for both pages: { t, warn } or null when there is nothing to say. Quiet between the days (after Rounds 1 and 3) isn't a delay
  function say(season, now = Date.now()) {
    const D = DRAFTS[season], f = read(season); if (!D) return null; const at = x => new Date(x).toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit' }), day = x => (new Date(x).toDateString() === new Date(now).toDateString() ? '' : `${new Date(x).toLocaleDateString('en-US', { weekday: 'short' })} `);
    if (f && f.off) return { t: 'Live picks are off.', off: true }; if (f && f.whole) return { t: `Live picks: all ${f.total} are in.`, whole: true };
    if (now < D.from) return { t: `From ${D.says}, the real picks come in here by themselves, from Wikipedia's page for the draft. What you enter counts ahead of them.`, soon: true };
    if (f && !f.run && f.rows.length) return { t: `Live picks: pick 1 isn't on the page right now, but ${f.rows.length} after it ${f.rows.length === 1 ? 'is' : 'are'}, and ${f.rows.length === 1 ? 'it counts' : 'they count'}.`, warn: true };
    if (!f || !f.run) return now > D.to && !(f && f.top) ? null : { t: f && f.err ? 'The live picks can\'t be read right now. Enter the ones you know.' : 'Live picks: none yet.', warn: !!(f && f.err) };
    const quiet = now - f.moved, holes = f.rows.filter(r => r[0] > f.run).length, off = f.err === 'net' ? ` It couldn't be asked just now, so this is from ${day(f.got)}${at(f.got)}.` : f.err ? ' The page there has lost some picks since, so the last good list is used.' : '', brk = f.next === 2 && f.rd === 1 || f.next === 4 && f.rd === 3;
    return { t: `Live picks: 1 to ${f.run} are in (Round ${f.rd})${holes ? `, and ${holes} after that` : ''}, the last at ${day(f.moved)}${at(f.moved)}.${off}${!off && !brk && quiet > STALE && now < D.to ? ` Nothing new for ${Math.round(quiet / 6e4)} minutes: it may be behind, so enter the ones you know.` : ''}`, warn: !!off || (!brk && quiet > STALE) };
  }
  return { KEY, DRAFTS, EVERY, STALE, AHEAD, LOST, LEAST, parse, reach, read, take, match, ask, watch, turn, say, save };
})();
