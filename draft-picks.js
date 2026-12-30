// Where each man of the draft class stands: what was typed on this device, the real picks on file, then the consensus board. Dec 30 2026, owner: "Can I have the option of updating player draft picks as the draft goes on?"
// One rule for both pages that read it, prospects.html (which writes) and draft-board.html (which only reads), so a man can't be on one pick there and another here.
// Kept in this browser as { season, picks: { 'WR|name': 12 }, made: { 'WR|name': 1, 'TE|name': 'u' }, all }. picks: the numbers. made: which of them really happened (1), and who went undrafted ('u'); a number
// without it is a what-if. all: every pick is being entered, so whoever isn't is still waiting. Edits belong to one class; a flat object is from before Dec 14 2026 and counts as the 2027 class's (NUMBERS.md N103).
window.draftPicks = (() => {
  const KEY = 'dtc_pros_pick_v1', LEGACY = 2027, LAST = 262;      // LAST: the longest draft since 1994, the highest pick that can be typed (N290)
  const nn = s => String(s || '').normalize('NFKD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/['’.]/g, '').replace(/\b(jr|sr|ii|iii|iv|v)\b/g, '').replace(/[^a-z0-9]+/g, ' ').trim();
  const whole = v => Number.isInteger(v) && v >= 1;
  const key = (pos, n) => `${pos}|${nn(n)}`, obj = x => (x && typeof x === 'object' && !Array.isArray(x) ? x : {});
  function read(season) {
    let o = {}; try { o = obj(JSON.parse(localStorage.getItem(KEY) || '{}')); } catch (e) { /* unreadable: no edits */ }
    const flat = !('picks' in o) && !('season' in o); if ((flat ? LEGACY : Number(o.season)) !== season) return { picks: {}, made: {}, all: 0 };
    const picks = Object.fromEntries(Object.entries(obj(flat ? o : o.picks)).map(([k, v]) => [k, typeof v === 'string' && v.trim() ? Number(v) : v]).filter(([, v]) => whole(v) && v <= LAST));      // a number typed as text is one; anything else that isn't a pick is dropped
    return { picks, made: { ...obj(o.made) }, all: o.all && !flat ? 1 : 0 };
  }
  const write = (season, E) => { try { localStorage.setItem(KEY, JSON.stringify({ season, picks: E.picks, made: E.made, ...(E.all ? { all: 1 } : {}) })); return true; } catch (e) { return false; } };
  // E: read()'s edits. file: draft_latest.json for this class (picks: { 'name|WR': { pick, rd } }), or null. as: the page's own way to key a name in that file (nicknames)
  function stand(E, file, as = nn) {
    const F = {}; Object.entries((file && file.picks) || {}).forEach(([k, v]) => { if (!v || !whole(v.pick)) return; const i = k.lastIndexOf('|'); F[`${k.slice(i + 1)}|${as(k.slice(0, i))}`] = v; });
    const got = Object.values(F), rd = Math.max(0, ...got.map(v => v.rd || 0)), done = rd >= 7, typed = Object.keys(E.made).filter(k => E.made[k] === 1 && E.picks[k]);      // done: a file with no Round 7 pick yet was saved partway, so a man it lacks isn't "undrafted"
    const last = Math.max(0, ...got.map(v => v.pick), ...(E.all ? typed.map(k => E.picks[k]) : []));      // everything up to here is known: a man without a pick is still there after it
    // { pick, made, src, rd }, { gone } for a man who went undrafted, or null: still on the board's own number. src: typed, file, edit (a what-if), wait (his number has passed and he's still there). other: the file's number where the typed one differs
    function at(pos, n, board) {
      const k = key(pos, n), m = E.made[k], e = E.picks[k], f = F[`${pos}|${as(n)}`];
      if (m === 'u') return { gone: true, src: 'typed', other: f ? f.pick : null };
      if (m && e) return { pick: e, made: true, src: 'typed', rd: f && f.pick === e ? f.rd : null, other: f && f.pick !== e ? f.pick : null };
      if (f) return { pick: f.pick, made: true, src: 'file', rd: f.rd || null };
      if (done) return { gone: true, src: 'file' };
      const g = e || board; if (last && g && g <= last) return { pick: Math.min(LAST, last + 1), made: false, src: 'wait' };
      return e ? { pick: e, made: false, src: 'edit' } : null;
    }
    // real picks at a position of men who aren't on the page's list (`has`: his key, the name as `as` has it -> is he): each still takes a place among the receivers
    const others = (pos, has) => [...new Map([...Object.keys(F).filter(k => k.startsWith(`${pos}|`)).map(k => [k, F[k].pick]), ...typed.filter(k => k.startsWith(`${pos}|`)).map(k => [`${pos}|${as(k.slice(pos.length + 1))}`, E.picks[k]])]).entries()].filter(([k]) => !has(k)).map(([k, pick]) => ({ k, pick }));
    return { at, others, rd, done, last, typed: typed.length, gone: Object.values(E.made).filter(v => v === 'u').length };
  }
  return { KEY, LAST, nn, key, read, write, stand };
})();
