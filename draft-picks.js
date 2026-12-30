// Where each man of the draft class stands: what was typed on this device, the real picks on file, the live ones (draft-feed.js), then the consensus board. Dec 30 2026, owner: "Can I have the option of updating player draft picks as the draft goes on?"
// One rule for both pages that read it, prospects.html (which writes) and draft-board.html (which only reads), so a man can't be on one pick there and another here.
// Kept in this browser as { season, picks: { 'WR|name': 12 }, made: { 'WR|name': 1, 'TE|name': 'u' }, all, over }. picks: the numbers. made: which of them really happened (1), and who went undrafted ('u'); a number
// without it is a what-if. all: every pick is being entered, so whoever isn't is still waiting; over: the draft is done, so whoever isn't entered, in the file or on the live list went undrafted. Edits belong to one class; a flat object is from before Dec 14 2026 and counts as the 2027 class's (NUMBERS.md N103).
window.draftPicks = (() => {
  const KEY = 'dtc_pros_pick_v1', LEGACY = 2027, LAST = 262;      // LAST: the longest draft since 1994, the highest pick that can be typed (N290)
  const nn = s => String(s || '').normalize('NFKD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/['’.]/g, '').replace(/\b(jr|sr|ii|iii|iv|v)\b/g, '').replace(/[^a-z0-9]+/g, ' ').trim();
  const whole = v => Number.isInteger(v) && v >= 1;
  const key = (pos, n) => `${pos}|${nn(n)}`, obj = x => (x && typeof x === 'object' && !Array.isArray(x) ? x : {});
  function read(season) {
    let o = {}; try { o = obj(JSON.parse(localStorage.getItem(KEY) || '{}')); } catch (e) { /* unreadable: no edits */ }
    const flat = !('picks' in o) && !('season' in o); if ((flat ? LEGACY : Number(o.season)) !== season) return { picks: {}, made: {}, all: 0, over: 0 };
    const picks = Object.fromEntries(Object.entries(obj(flat ? o : o.picks)).map(([k, v]) => [k, typeof v === 'string' && v.trim() ? Number(v) : v]).filter(([, v]) => whole(v) && v <= LAST));      // a number typed as text is one; anything else that isn't a pick is dropped
    return { picks, made: { ...obj(o.made) }, all: o.all && !flat ? 1 : 0, over: o.over && !flat ? 1 : 0 };
  }
  const write = (season, E) => { try { localStorage.setItem(KEY, JSON.stringify({ season, picks: E.picks, made: E.made, ...(E.all ? { all: 1 } : {}), ...(E.over ? { over: 1 } : {}) })); return true; } catch (e) { return false; } };
  // E: read()'s edits. file: draft_latest.json for this class (picks: { 'name|WR': { pick, rd } }), or null. as: the page's own way to key a name in that file (nicknames). live: { feed (draftFeed.read), picks
  // (draftFeed.match) } or null. The file counts ahead of the live list, man by man and number by number, and once the file is whole the live list isn't used
  function stand(E, file, as = nn, live = null) {
    const F = {}; Object.entries((file && file.picks) || {}).forEach(([k, v]) => { if (!v || !whole(v.pick)) return; const i = k.lastIndexOf('|'); F[`${k.slice(i + 1)}|${as(k.slice(0, i))}`] = v; });
    const filed = Object.values(F);
    const rd = Math.max(0, ...filed.map(v => v.rd || 0)), full = rd >= 7 && file.whole !== false;      // full: a file with no Round 7 pick yet, or one its writer hasn't seen settle (update-ktc.mjs `whole`), was saved partway, so a man it lacks isn't "undrafted"
    const L = !full && live && live.feed && !live.feed.off ? live.feed : null, held = new Set(filed.map(v => v.pick)), off = {}; if (L) Object.entries(live.picks || {}).forEach(([k, v]) => { const i = k.lastIndexOf('|'), q = `${k.slice(i + 1)}|${as(k.slice(0, i))}`; if (!F[q]) (held.has(v.pick) ? off : F)[q] = { ...v, live: true }; });
    const over = !!E.over, done = full || !!(L && L.whole) || over, typed = Object.keys(E.made).filter(k => E.made[k] === 1 && E.picks[k]);
    // (Dec 30, Gemini) A number you typed for a man is his: whoever the live list has there gives it up, a wrong pick on the page or the same man under another spelling. Not on a finished list that has your man at another
    // number: that one adds up, so both stand and the clash is said. off: who gave a number up; he is back on the board, or, with the draft over, stays where the list had him: nobody is "undrafted" because of what was typed for somebody else, nor because a file saved partway has another man, or his own name spelled another way, at his number (Dec 30, Fable)
    const asKey = k => `${k.slice(0, k.indexOf('|'))}|${as(k.slice(k.indexOf('|') + 1))}`; typed.forEach(k => { const me = asKey(k); Object.keys(F).filter(q => q !== me && F[q].live && F[q].pick === E.picks[k] && !(L.whole && F[me])).forEach(q => { off[q] = F[q]; delete F[q]; }); });
    const last = Math.max(0, ...filed.map(v => v.pick), L ? L.run : 0, ...(E.all ? typed.map(k => E.picks[k]) : []));      // everything up to here is known: a man without a pick is still there after it. The live list counts as far as it has no holes
    // { pick, made, src, rd }, { gone } for a man who went undrafted, or null: still on the board's own number. src: typed, file, live, edit (a what-if), wait (his number has passed and he's still there). other: the file's or the live list's number where the typed one differs, by: which of the two
    function at(pos, n, board) {
      const k = key(pos, n), m = E.made[k], e = E.picks[k], f = F[`${pos}|${as(n)}`];
      const by = !f ? null : f.live ? 'live' : 'file';
      if (m === 'u') return { gone: true, src: 'typed', other: f ? f.pick : null, by };
      if (m && e) return { pick: e, made: true, src: 'typed', rd: f && f.pick === e ? f.rd : null, other: f && f.pick !== e ? f.pick : null, by };
      if (f) return { pick: f.pick, made: true, src: f.live ? 'live' : 'file', rd: f.rd || null };
      if (done && off[`${pos}|${as(n)}`]) return { pick: off[`${pos}|${as(n)}`].pick, made: true, src: 'live', rd: off[`${pos}|${as(n)}`].rd || null };
      if (done) return { gone: true, src: full ? 'file' : L && L.whole ? 'live' : 'over' };
      const g = e || board; if (last && g && g <= last) return { pick: Math.min(LAST, last + 1), made: false, src: 'wait' };
      return e ? { pick: e, made: false, src: 'edit' } : null;
    }
    // real picks at a position of men who aren't on the page's list (`has`: his key, the name as `as` has it -> is he): each still takes a place among the receivers. Not one of the file's at a number you typed for a man the
    // file doesn't have: that's him, under another spelling. Nor, once the draft is over, one of the file's at the number and position where the live list has a man of ours the file lacks (twice), unless you moved him from there yourself
    const spelled = k => typed.some(t => E.picks[t] === F[k].pick && asKey(t) !== k && !F[asKey(t)]);
    const twice = (k, has) => done && F[k] && !F[k].live && Object.keys(off).some(q => off[q].pick === F[k].pick && q.split('|')[0] === k.split('|')[0] && has(q) && !Object.keys(E.made).some(m => asKey(m) === q));
    const others = (pos, has) => [...new Map([...Object.keys(F).filter(k => k.startsWith(`${pos}|`) && !spelled(k)).map(k => [k, F[k].pick]), ...typed.filter(k => k.startsWith(`${pos}|`)).map(k => [`${pos}|${as(k.slice(pos.length + 1))}`, E.picks[k]])]).entries()].filter(([k]) => !has(k) && !twice(k, has)).map(([k, pick]) => ({ k, pick }));
    // who else really went at a number: { k, live } or null. A man typed at another number, or as undrafted, no longer holds the file's or the list's
    function holder(k, n) { const t = typed.find(x => x !== k && E.picks[x] === n); if (t) return { k: t }; const f = Object.keys(F).find(x => F[x].pick === n); if (!f) return null; const [pos, name] = [f.slice(0, f.indexOf('|')), f.slice(f.indexOf('|') + 1)], me = Object.keys(E.made).some(x => x.startsWith(`${pos}|`) && as(x.slice(pos.length + 1)) === name) || (k.startsWith(`${pos}|`) && as(k.slice(pos.length + 1)) === name); return me ? null : { k: f, file: !F[f].live, live: !!F[f].live }; }
    return { at, others, holder, has: n => typed.some(k => E.picks[k] === n), rd, full, done, over, last, filed: Math.max(0, ...filed.map(v => v.pick)), live: L ? { run: L.run, whole: L.whole, seven: L.rows ? L.rows.some(r => r[1] >= 7) : false } : null, typed: typed.length, gone: Object.values(E.made).filter(v => v === 'u').length };
  }
  return { KEY, LAST, nn, key, read, write, stand };
})();
