// The class menu of the two beta views, Rookies 2.0 Beta (rookies-beta.html) and Prospects 2.0 Beta (prospects.html). Dec 22 2026, owner: "can we add a feature to select which classes I want to
// view as well as an all classes filter. Then I'd be able to look at all Blue Chip Tight ends for example".
// One class, all of them, or any set of them. Each page keeps one S from make() and draws its own list; this file only hands over the menu, the year buttons and the words. A closed class (2024,
// until January's own tests are done) can't be picked and isn't part of "All classes".
window.betaClasses = {
  // years: every class with players, newest first. done: the ones with results. now: the class shown first
  make: (now, held, years, done) => ({ held, years, done, mode: 'one', one: now, picks: new Set() }),
  has: (S, y) => S.mode === 'all' || (S.mode === 'one' ? y === S.one : S.picks.has(y)),
  // the menu's three kinds of choice. "Pick classes" starts from what is on screen, and later from the last set picked
  set(S, v) {
    if (v === 'pick' && !S.picks.size) S.picks = new Set(S.mode === 'all' ? S.years : [S.one]);
    S.mode = v === 'all' || v === 'pick' ? v : 'one'; if (S.mode === 'one') S.one = +v;
  },
  // a year button, or one of the three beside them
  pick(S, k) { if (k === 'all') S.picks = new Set(S.years); else if (k === 'done') S.picks = new Set(S.done); else if (k === 'none') S.picks = new Set(); else S.picks.has(+k) ? S.picks.delete(+k) : S.picks.add(+k); },
  say(S) {      // after "12 of 64 tight ends, "
    if (S.mode === 'all') return `all classes${S.held.length ? ` but ${S.held.join(', ')}` : ''}`;
    const y = [...S.picks].sort((a, b) => a - b); return y.length > 3 ? (y[y.length - 1] - y[0] === y.length - 1 ? `classes ${y[0]}–${y[y.length - 1]}` : `${y.length} classes`) : `class${y.length === 1 ? '' : 'es'} ${y.join(', ')}`;
  },
  label: S => S.mode === 'pick' ? `${S.picks.size} class${S.picks.size === 1 ? '' : 'es'}` : 'Pick classes…',
  menu(S, id, cls) {
    const o = (v, t, x = '') => `<option value="${v}"${x || (String(S.mode === 'one' ? S.one : S.mode) === String(v) ? ' selected' : '')}>${t}</option>`;
    return `<select id="${id}" aria-label="Draft class" class="${cls}">${o('all', 'All classes')}${o('pick', this.label(S))}<optgroup label="One class">${[...S.years, ...S.held].sort((a, b) => b - a).map(y => S.held.includes(y) ? o(y, `${y} class (closed)`, ' disabled') : o(y, `${y} class`)).join('')}</optgroup></select>`;
  },
  buttons(S, cls) {      // cls: the page's own class for a 44px button
    if (S.mode !== 'pick') return '';
    const off = 'border border-slate-300 dark:border-slate-700 text-slate-700 dark:text-slate-300', b = (k, t, on, x = '') => `<button type="button" data-cp="${k}"${on == null ? '' : ` aria-pressed="${on}"`}${x} class="${cls} min-w-[44px] px-1 sm:px-3 text-xs font-bold ${on ? 'bg-blue-600 text-white border border-blue-600' : off}">${t}</button>`;
    return `<div role="group" aria-label="Classes to show"><div class="grid grid-cols-3 sm:flex gap-1.5">${b('all', 'All')}${b('done', 'With results')}${b('none', 'Clear')}</div><div class="grid grid-cols-5 sm:flex sm:flex-wrap gap-1.5 mt-1.5">${[...S.years, ...S.held].sort((a, b) => b - a).map(y => S.held.includes(y) ? b(y, y, null, ` disabled title="The ${y} class is closed until after this season" style="opacity:.45"`) : b(y, y, S.picks.has(y))).join('')}</div></div>`;
  },
  // a long list: the first few rows, then all of it, or 50 more at a time when it's over 60. n: rows drawn now. most: 60, or what the page asks for (Prospects' All: 130, so a
  // whole class, up to 86 players, is still one tap)
  more: (n, total, most = 60) => n >= total ? 'Show fewer' : total <= most ? `Show all ${total}` : `Show ${Math.min(50, total - n)} more (${n} of ${total} shown)`,
  next: (n, total, first, most = 60) => n >= total ? first : total <= most ? total : n + 50,
};
