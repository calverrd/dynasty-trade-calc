// Scrapes KeepTradeCut dynasty rankings and writes:
//   ./ktc.json          – today's values (what index.html loads)
//   ./ktc-history.json  – one compact snapshot per day (last 120 days) for the trend graphs
// Step 1: KTC's JSON endpoint (/dynasty-rankings/player-pool). Since Nov 2026 the
//         rankings page ships `playersArray = []` and loads players from this URL.
// Step 2: plain fetch() of the HTML + parse `playersArray` (the old page format).
// Step 3 (fallback): headless Chromium via Playwright, wait for window.playersArray to fill.
// Each step counts as failed if it returns fewer than MIN_PLAYERS, so the next one is tried.
// Also attaches Sleeper player IDs (so KTC-only players can be matched to Sleeper rosters)
// and writes depth.json (RB depth charts + injury status from Sleeper's players file).
// Fails (non-zero exit) if every step comes up short, so a bad scrape
// never overwrites good data.

import { readFileSync, writeFileSync, existsSync, renameSync } from "node:fs";

const URL = "https://keeptradecut.com/dynasty-rankings";
const POOL_URL = "https://keeptradecut.com/dynasty-rankings/player-pool";
const SLEEPER_PLAYERS = "https://api.sleeper.app/v1/players/nfl";
const OUT = "ktc.json";
const HISTORY = "ktc-history.json";
const DEPTH = "depth.json";
const NAMES = "data/sleeper-names.json";
const CHART = "data/depth-chart.json";
const DRAFT_OUT = "draft_latest.json";
const DRAFT_CSV = "https://github.com/nflverse/nflverse-data/releases/download/draft_picks/draft_picks.csv";
// refresh guards and the history length: NUMBERS.md N76
const HISTORY_DAYS = 120;
const MIN_PLAYERS = 300;
const MIN_VALUED = 250;      // players with both a superflex and a 1QB value (a renamed value field reads as all zeros)
const MIN_TOP = 5000;        // KTC's top asset is 9999; a much lower top means a broken scrape
const MIN_DEPTH_TEAMS = 30;  // depth.json: 32 NFL teams
const MIN_DRAFT_PICKS = 40;  // draft_latest.json: a real draft has 100+ QB/RB/WR/TE picks
const TIMEOUT_MS = 60000;    // per request, so one hung download can't use up the job's 15 minutes
// Write to a temp file, check it parses, then swap it in (never leaves a half-written file)
function writeAtomic(path, text) {
  const tmp = path + ".tmp";
  writeFileSync(tmp, text);
  JSON.parse(readFileSync(tmp, "utf8"));
  renameSync(tmp, path);
}
const UA =
  "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 " +
  "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36";

// Same normalisation index.html uses (accents stripped too: the page's normName did this, this copy didn't; Dec 13)
export function normName(s) {
  return String(s || "").normalize("NFKD").replace(/[\u0300-\u036f]/g, "").toLowerCase()
    .replace(/['’.]/g, "")
    .replace(/\b(jr|sr|ii|iii|iv|v)\b/g, "")
    .replace(/[^a-z0-9]+/g, " ")
    .trim();
}

// FantasyCalc / Sleeper spelling -> KTC spelling, both sides normalised with normName. A copy of index.html's
// NAME_ALIASES: tests/site/check_data.py fails if the two lists differ. (Dec 13, Gemini audit pass 2: five KTC players
// had no Sleeper id because Sleeper spells them differently.)
export const NAME_ALIASES = {
  'hollywood brown': 'marquise brown', 'chig okonkwo': 'chigoziem okonkwo', 'cameron ward': 'cam ward',
  'joshua palmer': 'josh palmer', 'gabe davis': 'gabriel davis', 'mitchell trubisky': 'mitch trubisky',
  'nathaniel dell': 'tank dell', 'ken walker': 'kenneth walker', 'kenneth walker': 'kenneth walker',
  'joshua dobbs': 'josh dobbs', 'dj chark': 'dj chark', 'tutu atwell': 'tutu atwell', 'jeffery wilson': 'jeff wilson',
  'cedrick wilson': 'cedrick wilson', 'scotty miller': 'scott miller', 'olabisi johnson': 'bisi johnson',
  'kenny gainwell': 'kenneth gainwell', 'matt hibner': 'matthew hibner', 'zonovan knight': 'bam knight',
  'kc concepcion': 'kevin concepcion', 'jam miller': 'jamarion miller',
};
export const aliasKey = (n) => { const k = normName(n); return NAME_ALIASES[k] || k; };
// A player's QB / RB / WR / TE position: his own, or the first of his fantasy positions that is one (two-way players are
// listed by their other position first: Travis Hunter is CB, WR in Sleeper)
const OFF_POS = ["QB", "RB", "WR", "TE"];
export const offPos = (p) => (OFF_POS.includes(p.position) ? p.position : (p.fantasy_positions || []).find((x) => OFF_POS.includes(x)));

// Pull the array literal that follows `playersArray =` using bracket matching
// (safer than a regex if a player name ever contains "];").
// (Dec 13) a player who had a Sleeper ID yesterday keeps it when today's match misses him (a spelling change at KTC or
// Sleeper). (Dec 14, Gemini's confirmation pass TC-C3) only while Sleeper's list today still has that ID under the same
// offensive position: a stale or re-positioned ID would otherwise stick for good. Tested in check_ktc_names.mjs.
export function keepPrevIds(players, prevPlayers, all) {
  const prevIds = new Map((prevPlayers || []).filter((p) => p.sleeperId).map((p) => [`${p.playerName}|${p.position}`, String(p.sleeperId)]));
  let filled = 0, dropped = 0;
  for (const p of players) {
    if (p.position === "RDP" || p.sleeperId) continue;
    const sid = prevIds.get(`${p.playerName}|${p.position}`);
    if (!sid) continue;
    if (all && all[sid] && offPos(all[sid]) === p.position) { p.sleeperId = sid; filled++; } else dropped++;
  }
  return { filled, dropped };
}

export function extractPlayersArray(html) {
  const m = html.match(/playersArray\s*=\s*\[/);
  if (!m) return null;
  let i = m.index + m[0].length - 1; // at "["
  const start = i;
  let depth = 0, inStr = false, quote = "", esc = false;
  for (; i < html.length; i++) {
    const c = html[i];
    if (inStr) {
      if (esc) esc = false;
      else if (c === "\\") esc = true;
      else if (c === quote) inStr = false;
      continue;
    }
    if (c === '"' || c === "'") { inStr = true; quote = c; }
    else if (c === "[") depth++;
    else if (c === "]" && --depth === 0) {
      return JSON.parse(html.slice(start, i + 1));
    }
  }
  return null;
}

function valueBlock(v) {
  if (!v || typeof v !== "object") return { value: 0 };
  const out = { value: Number(v.value) || 0 };
  // KTC TE-premium tiers: tep (+0.5), tepp (+1.0), teppp (+1.5)
  for (const k of ["tep", "tepp", "teppp"]) {
    if (v[k] && v[k].value != null) out[k] = { value: Number(v[k].value) || 0 };
  }
  return out;
}

export function normalize(raw, sleeperIndex) {
  return raw
    .filter((p) => p && p.playerName)
    .map((p) => {
      const out = {
        playerName: p.playerName,
        position: p.position,
        team: p.team ?? null,
        superflexValues: valueBlock(p.superflexValues),
        oneQBValues: valueBlock(p.oneQBValues),
      };
      const age = Number(p.age);
      if (Number.isFinite(age) && age > 15 && age < 50) out.age = Math.round(age * 10) / 10;
      if (sleeperIndex && p.position !== "RDP") {
        const sid = sleeperIndex.get(`${aliasKey(p.playerName)}|${p.position}`) || sleeperIndex.get(`${aliasKey(p.playerName)}|*`);
        if (sid) out.sleeperId = sid;
      }
      return out;
    });
}

// Compact daily snapshot: "Name|POS" -> [sf, 1qb]  (TEs: [sf, 1qb, sfTep, sfTepp, sfTeppp, 1qbTep, 1qbTepp, 1qbTeppp])
export function snapshot(players) {
  const snap = {};
  for (const p of players) {
    const sf = p.superflexValues, oq = p.oneQBValues;
    const row = [sf.value, oq.value];
    if (p.position === "TE") {
      row.push(sf.tep?.value ?? sf.value, sf.tepp?.value ?? sf.value, sf.teppp?.value ?? sf.value,
               oq.tep?.value ?? oq.value, oq.tepp?.value ?? oq.value, oq.teppp?.value ?? oq.value);
    }
    snap[`${p.playerName}|${p.position}`] = row;
  }
  return snap;
}

export function mergeHistory(prev, dateKey, snap, keepDays = HISTORY_DAYS) {
  const days = { ...(prev && prev.days ? prev.days : {}) };
  days[dateKey] = snap;
  const keys = Object.keys(days).sort();
  for (const k of keys.slice(0, Math.max(0, keys.length - keepDays))) delete days[k];
  return { version: 1, updatedAt: new Date().toISOString(), days };
}

async function sleeperPlayers() {
  try {
    const res = await fetch(SLEEPER_PLAYERS, { headers: { "User-Agent": UA }, signal: AbortSignal.timeout(TIMEOUT_MS) });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return await res.json();
  } catch (e) {
    console.warn(`Sleeper players download failed (${e.message})`);
    return null;
  }
}

// depth.json: every NFL team's RBs in Sleeper depth-chart order, with injury status, for the hub's
// handcuff and stash cards, plus every QB/RB/WR/TE out long-term (IR / PUP / NFI / suspended). Small (about 30 KB) so the browser never needs Sleeper's 5 MB players file.
export function buildDepth(all) {
  const teams = {};
  for (const [id, p] of Object.entries(all || {})) {
    if (p.position !== "RB" || !p.team || !p.active) continue;
    const order = Number(p.depth_chart_order);
    const inj = p.injury_status || (/injured reserve|physically unable/i.test(p.status || "") ? "IR" : null);
    (teams[p.team] = teams[p.team] || []).push({
      sid: id,
      n: p.full_name || `${p.first_name || ""} ${p.last_name || ""}`.trim(),
      o: p.depth_chart_position === "RB" && Number.isFinite(order) ? order : 99,
      inj,
      age: p.age ?? null,
    });
  }
  for (const t of Object.keys(teams)) {
    teams[t].sort((a, b) => a.o - b.o || a.n.localeCompare(b.n));
    teams[t] = teams[t].slice(0, 5);
  }
  // Long-term absences at every skill position (Sleeper: IR, PUP, NFI, Sus); weekly Out / Questionable / Doubtful
  // and NA (practice squad) are left out. Keyed by Sleeper id. About 100 players.
  const out = {};
  for (const [id, p] of Object.entries(all || {})) {
    if (!["QB", "RB", "WR", "TE"].includes(p.position)) continue;
    const s = p.injury_status || (/injured reserve|physically unable/i.test(p.status || "") ? "IR" : "");
    if (/^(IR|PUP|NFI|Sus)/i.test(s)) out[id] = s;
  }
  // inj: Sleeper's injury details for every QB/RB/WR/TE listed IR, PUP, NFI, Sus, Out or Doubtful, keyed by Sleeper id:
  // [status, body part, notes], e.g. ["Out", "Knee - ACL", ""] or ["IR", "Knee - ACL", "Surgery"]. Questionable is left
  // out: Sleeper keeps an old body part on healthy players (a past ACL on a Questionable tag). The trade card's
  // "Worth knowing" line reads it. About 260 players, under 10 KB.
  const inj = {};
  for (const [id, p] of Object.entries(all || {})) {
    if (!["QB", "RB", "WR", "TE"].includes(p.position)) continue;
    const s = p.injury_status || (/injured reserve|physically unable/i.test(p.status || "") ? "IR" : "");
    if (/^(IR|PUP|NFI|Sus|Out|Doubtful)/i.test(s)) inj[id] = [s, String(p.injury_body_part || ""), String(p.injury_notes || "")];
  }
  return { updatedAt: new Date().toISOString(), teams, out, inj };
}

// data/depth-chart.json: every NFL team's QB / RB / WR / TE depth chart from Sleeper (the Scout tab's Depth Charts),
// kept apart from depth.json, whose team lists the handcuff / stash / injury code reads as RBs only. Columns
// [sleeperId, name, slot, order, injury, gsisId]; WRs keep Sleeper's LWR / RWR / SWR slot but share one order
// (1, 2, 3 … across all three). Players without a depth-chart slot are left out. About 600 players.
// off (Dec 29): the hurt among those left out, by team, in the same columns with their plain position as the slot. Sleeper keeps a receiver's place in
// the order when he goes on injured reserve and mostly drops his side (Puka Nacua: 8th, no slot), so Depth Charts never had him. A list of its own, so
// the readers of teams (projections, streamers, the report, the next man up) see what they always saw. Order 99 = Sleeper gives none.
const CHART_SLOTS = new Set(["QB", "RB", "LWR", "RWR", "SWR", "TE"]);
const CHART_OUT = /^(Out|IR|PUP|Sus|NFI|COV)/i;   // the page's own list of who is out (index.html renderDepthCharts, hurt)
// Sleeper fills gsis_id for only ~1 in 5 depth-chart players (mostly veterans). The weekly stats files carry each
// player's Sleeper id (sl), so the newest ones fill the rest: that's what lets an unranked backup open his stats card.
function statsGidBySleeper() {
  const m = new Map();
  try {
    const idx = JSON.parse(readFileSync("data/stats/index.json", "utf8"));
    const cur = Number(idx.current);
    for (const y of [cur - 1, cur]) {   // older first, so the current season wins
      const f = `data/stats/${y}.json`;
      if (!existsSync(f)) continue;
      const d = JSON.parse(readFileSync(f, "utf8"));
      for (const [gid, pl] of Object.entries(d.players || {})) if (pl && pl.sl) m.set(String(pl.sl), gid);
    }
  } catch (e) { console.warn(`stats gid map skipped (${e.message})`); }
  return m;
}
export function buildDepthChart(all, gidBySl = statsGidBySleeper()) {
  const teams = {}, off = {};
  let count = 0;
  for (const [id, p] of Object.entries(all || {})) {
    if (!["QB", "RB", "WR", "TE"].includes(p.position) || !p.team || !p.active) continue;
    const slot = p.depth_chart_position, order = Number(p.depth_chart_order);
    const inj = p.injury_status || (/injured reserve|physically unable/i.test(p.status || "") ? "IR" : "");
    const row = (sl, o) => [id, p.full_name || `${p.first_name || ""} ${p.last_name || ""}`.trim(), sl, o, inj || "", p.gsis_id ? String(p.gsis_id).trim() : (gidBySl.get(String(id)) || "")];
    if (!CHART_SLOTS.has(slot) || !Number.isFinite(order)) {
      if (CHART_OUT.test(inj)) (off[p.team] = off[p.team] || []).push(row(p.position, p.depth_chart_order != null && Number.isFinite(order) ? order : 99));
      continue;
    }
    (teams[p.team] = teams[p.team] || []).push(row(slot, order));
    count++;
  }
  for (const m of [teams, off]) for (const t of Object.keys(m)) m[t].sort((a, b) => a[3] - b[3] || a[1].localeCompare(b[1]));
  return { updatedAt: new Date().toISOString(), count, cols: ["sid", "n", "slot", "o", "inj", "gid"], teams, off };
}

// data/sleeper-names.json: Sleeper id -> [name, position, team, yearsExp?, rookieYear?] for every fantasy-position player who is active, on a
// team, or ranked, so the League tab's Matchups box score can name kickers, defenses and deep bench players without
// the browser downloading Sleeper's full players file. Team defenses have no full_name: "Philadelphia Eagles", else
// the team code. Built from the same once-a-day download as depth.json.
const NAME_POS = new Set(["QB", "RB", "WR", "TE", "K", "DEF"]);
export function buildNames(all) {
  const p = {};
  for (const [id, x] of Object.entries(all || {})) {
    const pos = NAME_POS.has(x.position) ? x.position : (x.fantasy_positions || []).find((y) => NAME_POS.has(y));   // two-way players (Dec 13)
    if (!NAME_POS.has(pos)) continue;
    const ranked = Number.isFinite(Number(x.search_rank)) && Number(x.search_rank) < 9999999;
    if (!x.active && !x.team && !ranked) continue;
    const n = pos === "DEF"
      ? (`${x.first_name || ""} ${x.last_name || ""}`.trim() || id)
      : (x.full_name || `${x.first_name || ""} ${x.last_name || ""}`.trim());
    if (!n) continue;
    // 4th = Sleeper years_exp (0 = rookie; the Usage Chart's Rookies filter). 5th (Dec 24 2026), only for a man with no season behind him: his rookie year.
    // From February the coming class has 0 years as well, and the page has to know them apart: a league's free agents don't include players its own draft is still to come for
    const yx = Number(x.years_exp), ry = yx > 0 ? 0 : Number((x.metadata || {}).rookie_year) || 0;
    p[id] = ry ? [n, pos, x.team || "", 0, ry] : Number.isFinite(yx) ? [n, pos, x.team || "", yx] : [n, pos, x.team || ""];
  }
  return { updatedAt: new Date().toISOString(), count: Object.keys(p).length, p };
}

export function sleeperIndex(all) {
  try {
    if (!all) throw new Error("no players file");
    const idx = new Map();
    const byName = new Map();
    for (const [id, p] of Object.entries(all)) {
      const pos = offPos(p);
      if (!pos) continue;
      const name = p.full_name || `${p.first_name || ""} ${p.last_name || ""}`;
      const key = aliasKey(name);
      if (!key) continue;
      const k = `${key}|${pos}`;
      // Prefer players currently on a team / active when names collide
      const score = (p.team ? 2 : 0) + (p.active ? 1 : 0);
      const prev = idx.get(k);
      if (!prev || score > prev.score) idx.set(k, { id, score });
      byName.set(key, (byName.get(key) || 0) + 1);
    }
    const out = new Map();
    for (const [k, v] of idx) out.set(k, v.id);
    for (const [k, v] of idx) {
      const nm = k.split("|")[0];
      if (byName.get(nm) === 1) out.set(`${nm}|*`, v.id); // unique name: position-agnostic fallback
    }
    console.log(`Sleeper index: ${out.size} keys`);
    return out;
  } catch (e) {
    console.warn(`Sleeper players lookup failed (${e.message}); continuing without sleeperIds`);
    return null;
  }
}

function requireEnough(arr, label) {
  if (!Array.isArray(arr)) throw new Error(`${label}: no player array`);
  if (arr.length < MIN_PLAYERS) throw new Error(`${label}: only ${arr.length} entries`);
  return arr;
}

async function viaPool() {
  const res = await fetch(POOL_URL, {
    headers: {
      "User-Agent": UA,
      Accept: "application/json,text/plain,*/*",
      "Accept-Language": "en-US,en;q=0.9",
      Referer: URL,
    },
    signal: AbortSignal.timeout(TIMEOUT_MS),
  });
  if (!res.ok) throw new Error(`player-pool HTTP ${res.status}`);
  const j = await res.json();
  const arr = Array.isArray(j) ? j : (j && (j.players || j.data));
  return requireEnough(arr, "player-pool");
}

async function viaFetch() {
  const res = await fetch(URL, {
    headers: {
      "User-Agent": UA,
      Accept: "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
      "Accept-Language": "en-US,en;q=0.9",
    },
    signal: AbortSignal.timeout(TIMEOUT_MS),
  });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  const arr = extractPlayersArray(await res.text());
  if (!arr) throw new Error("playersArray not found in HTML (likely bot protection)");
  return requireEnough(arr, "HTML playersArray");
}

async function viaPlaywright() {
  const { chromium } = await import("playwright");
  const browser = await chromium.launch({ headless: true });
  try {
    const page = await (await browser.newContext({ userAgent: UA, locale: "en-US" })).newPage();
    await page.goto(URL, { waitUntil: "domcontentloaded", timeout: 60000 });
    const read = () =>
      typeof playersArray !== "undefined" ? playersArray : window.playersArray; // eslint-disable-line no-undef
    await page.waitForFunction(
      (min) => {
        const a = typeof playersArray !== "undefined" ? playersArray : window.playersArray; // eslint-disable-line no-undef
        return Array.isArray(a) && a.length >= min;
      },
      MIN_PLAYERS,
      { timeout: 60000 }
    );
    let arr = await page.evaluate(read);
    if (!Array.isArray(arr)) arr = extractPlayersArray(await page.content());
    return requireEnough(arr, "Playwright");
  } finally {
    await browser.close();
  }
}


// draft_latest.json: QB/RB/WR/TE picks from the most recent NFL draft (nflverse), so the Prospects tab
// switches from projected picks to real ones automatically after the draft.
export function parseCsv(text) {
  const rows = []; let row = [], cur = "", q = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (q) { if (c === '"' && text[i + 1] === '"') { cur += '"'; i++; } else if (c === '"') q = false; else cur += c; }
    else if (c === '"') q = true;
    else if (c === ",") { row.push(cur); cur = ""; }
    else if (c === "\n" || c === "\r") { if (c === "\r" && text[i + 1] === "\n") i++; row.push(cur); rows.push(row); row = []; cur = ""; }
    else cur += c;
  }
  if (cur || row.length) { row.push(cur); rows.push(row); }
  return rows;
}
export const nnDraft = (s) => String(s || "").normalize("NFKD").replace(/[\u0300-\u036f]/g, "").toLowerCase()
  .replace(/['’.]/g, "").replace(/\b(jr|sr|ii|iii|iv|v)\b/g, "").replace(/[^a-z0-9]+/g, " ").trim();
// Is the draft all there? The pages count a player the file lacks as undrafted once it is, so a file saved with the first Round 7 pick in it mustn't say so (Fable, Dec 30 2026). Yes once Round 7 is in and the
// last pick is the same as in the file saved before it (the next run settles it). A file from before `last` was written counts as whole when it has a Round 7 pick
export function draftWhole(now, prev) {
  if (now.rounds < 7) return false; if (!prev || Number(prev.season) !== now.season) return false;
  if (prev.last == null) return Object.values(prev.picks || {}).some((v) => v && v.rd >= 7);
  return prev.last === now.last;
}
async function writeDraft() {
  try {
    const res = await fetch(DRAFT_CSV, { headers: { "User-Agent": UA }, signal: AbortSignal.timeout(TIMEOUT_MS) });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const rows = parseCsv(await res.text());
    const h = rows[0], ix = (k) => h.indexOf(k);
    const data = rows.slice(1).filter((r) => r.length >= h.length - 1);
    const season = Math.max(...data.map((r) => Number(r[ix("season")]) || 0));
    const picks = {}; let last = 0, rounds = 0;
    for (const r of data) {
      if (Number(r[ix("season")]) === season) { last = Math.max(last, Number(r[ix("pick")]) || 0); rounds = Math.max(rounds, Number(r[ix("round")]) || 0); }
      if (Number(r[ix("season")]) !== season || !["QB", "RB", "WR", "TE"].includes(r[ix("position")])) continue;
      picks[`${nnDraft(r[ix("pfr_player_name")])}|${r[ix("position")]}`] = { pick: Number(r[ix("pick")]), rd: Number(r[ix("round")]) };
    }
    const n = Object.keys(picks).length;
    // nflverse can list a new year with only a few rows early; keep the old file until the draft is really there
    if (n < MIN_DRAFT_PICKS) { console.warn(`Skipped ${DRAFT_OUT}: the ${season} draft has only ${n} QB/RB/WR/TE picks`); return; }
    let prev = null; try { prev = JSON.parse(readFileSync(DRAFT_OUT, "utf8")); } catch { /* the first one */ }
    const whole = draftWhole({ season, last, rounds }, prev);
    writeAtomic(DRAFT_OUT, JSON.stringify({ season, updatedAt: new Date().toISOString(), last, whole, picks }) + "\n");
    console.log(`Wrote ${DRAFT_OUT}: ${season} draft, ${Object.keys(picks).length} QB/RB/WR/TE picks, the last #${last}${whole ? "" : " (not settled yet)"}`);
  } catch (e) {
    console.warn(`Draft picks download failed (${e.message}); keeping the old ${DRAFT_OUT}`);
  }
}

async function main() {
  let raw = null;
  const errors = [];
  for (const [label, fn] of [["player-pool", viaPool], ["fetch()", viaFetch], ["Playwright", viaPlaywright]]) {
    try {
      raw = await fn();
      console.log(`${label}: found ${raw.length} entries`);
      break;
    } catch (e) {
      console.warn(`${label} failed: ${e.message}`);
      errors.push(e.message);
    }
  }
  if (!raw) throw new Error(`All KTC sources failed (${errors.join("; ")}). Not writing ${OUT}.`);

  await writeDraft();
  const all = await sleeperPlayers();
  if (all) {
    const depth = buildDepth(all);
    // a short or broken download keeps yesterday's file (the handcuff, stash and injury cards read it)
    if (Object.keys(depth.teams).length >= MIN_DEPTH_TEAMS) { writeAtomic(DEPTH, JSON.stringify(depth) + "\n"); console.log(`Wrote ${DEPTH}: ${Object.keys(depth.teams).length} teams`); }
    else console.warn(`Skipped ${DEPTH}: only ${Object.keys(depth.teams).length} teams`);
    try {
      const names = buildNames(all);
      // a short or broken download keeps yesterday's file
      if (names.count >= 1500) { writeFileSync(NAMES, JSON.stringify(names) + "\n"); console.log(`Wrote ${NAMES}: ${names.count} players`); }
      else console.warn(`Skipped ${NAMES}: only ${names.count} players`);
    } catch (e) { console.warn(`${NAMES} failed (${e.message})`); }
    try {
      const chart = buildDepthChart(all);
      // a short or broken download keeps yesterday's file
      if (chart.count >= 300 && Object.keys(chart.teams).length >= 30) { writeFileSync(CHART, JSON.stringify(chart) + "\n"); console.log(`Wrote ${CHART}: ${chart.count} players`); }
      else console.warn(`Skipped ${CHART}: only ${chart.count} players`);
    } catch (e) { console.warn(`${CHART} failed (${e.message})`); }
  }
  // a short or empty players file counts as unavailable (keeps yesterday's Sleeper IDs below)
  const allOk = all && Object.keys(all).length >= 1500 ? all : null;
  const players = normalize(raw, sleeperIndex(allOk));
  if (players.length < MIN_PLAYERS) {
    throw new Error(`Only ${players.length} players parsed (need ${MIN_PLAYERS}+). Not writing ${OUT}.`);
  }
  const valued = players.filter((p) => p.superflexValues.value > 0 && p.oneQBValues.value > 0).length;
  const top = Math.max(0, ...players.map((p) => p.superflexValues.value));
  if (valued < MIN_VALUED || !(top > MIN_TOP)) {
    throw new Error(`Values look broken: ${valued} players with both values (need ${MIN_VALUED}+), top superflex ${top} (need over ${MIN_TOP}). Not writing ${OUT}.`);
  }
  // Sleeper's players file unavailable today: keep yesterday's Sleeper IDs rather than dropping them all
  if (!allOk && existsSync(OUT)) {
    try {
      const prevIds = new Map(JSON.parse(readFileSync(OUT, "utf8")).players.filter((p) => p.sleeperId).map((p) => [`${p.playerName}|${p.position}`, p.sleeperId]));
      let kept = 0;
      for (const p of players) { const sid = p.position !== "RDP" && prevIds.get(`${p.playerName}|${p.position}`); if (sid) { p.sleeperId = sid; kept++; } }
      console.warn(`Sleeper IDs carried over from the previous ${OUT}: ${kept}`);
    } catch (e) { console.warn(`Couldn't carry over Sleeper IDs (${e.message})`); }
  } else if (allOk && existsSync(OUT)) {
    // (Dec 13) with today's file too: a player who had a Sleeper ID yesterday keeps it when today's match misses him
    // (a spelling change at KTC or Sleeper), so one bad day can't strip IDs; today's match wins whenever it finds one
    try {
      const { filled, dropped } = keepPrevIds(players, JSON.parse(readFileSync(OUT, "utf8")).players, allOk);
      if (filled) console.warn(`Sleeper IDs kept from the previous ${OUT} (today's match missed them): ${filled}`);
      if (dropped) console.warn(`Previous Sleeper IDs not kept (no longer in Sleeper's list, or another position there): ${dropped}`);
    } catch (e) { console.warn(`Couldn't fill Sleeper IDs from the previous ${OUT} (${e.message})`); }
  }

  const now = new Date();
  const data = { updatedAt: now.toISOString(), count: players.length, players };
  writeAtomic(OUT, JSON.stringify(data, null, 2) + "\n");
  console.log(`Wrote ${OUT} with ${players.length} players (${players.filter((p) => p.sleeperId).length} with Sleeper IDs). Top: ${players[0].playerName}`);

  let prev = null;
  if (existsSync(HISTORY)) {
    try { prev = JSON.parse(readFileSync(HISTORY, "utf8")); } catch { prev = null; }
  }
  const dateKey = now.toISOString().slice(0, 10);
  const hist = mergeHistory(prev, dateKey, snapshot(players));
  writeAtomic(HISTORY, JSON.stringify(hist) + "\n");
  console.log(`Wrote ${HISTORY}: ${Object.keys(hist.days).length} day(s) of history`);
}

if (import.meta.url === `file://${process.argv[1]}`) {
  main().catch((e) => {
    console.error(e);
    process.exit(1);
  });
}
