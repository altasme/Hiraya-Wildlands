// DES: BC faucet/sink model for a new account's first hours (D-DES-040). Reads the REAL engine and a data directory; changes nothing.
// Run: node documentation/design/balance/starter/bc_session.ts [--data DIR] [--runs N] [--starter beast_ph_01] [--out FILE]
// Model (PROPOSED, simplifications stated in the report): one Beast; package C encounters (encounter 1 = fixed advantage fight, 2-6 at L2-3, then forest L2-7);
// win = battle BC unless the wild Beast was captured; capture is tried on a win when the species is new (up to 3 capsules, chance at 60% wild HP);
// the player buys capsules when BC >= price and stock < 3; potions are not bought; Tamer and discovery rewards are not in the random model (see the worked timeline).
import { readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { loadCombatData } from "../../../../server/packages/data/src/index.ts";
import { simulate } from "../../../../tools/balance_sim/sim.ts";
const arg = (n: string, d: string) => { const i = process.argv.indexOf(`--${n}`); return i > 0 ? process.argv[i + 1]! : d; };
const dataDir = arg("data", join(import.meta.dirname, "..", "..", "..", "..", "data")); const runs = Number(arg("runs", "20")); const N = Number(arg("accounts", "500"));
const starter = arg("starter", "beast_ph_01"); const outFile = arg("out", "");
const data = loadCombatData(dataDir);
const J = (p: string) => JSON.parse(readFileSync(join(dataDir, p), "utf8"));
const hab = J("habitats/hab_dense_forest.json");
const yp = Number(arg("yieldpct", "100")) / 100;                                    // sensitivity: scale all bc_yield
const BC_YIELD: Record<string, number> = { common: 50 * yp, rare: 75 * yp, epic: 125 * yp };   // PROPOSED
const CAPSULE = Number(arg("capsule", "100")), START_CAPS = 3, BASE: Record<string, number> = { common: 45, rare: 30, epic: 15 };
const rar = (id: string) => J(`beasts/${id}.json`).rarity as string; const yld = (id: string) => J(`beasts/${id}.json`).exp_yield as number;
const wild: { id: string; w: number }[] = []; const rars: Record<string, string[]> = {};
for (const s of hab.species) (rars[rar(s.beast)] ??= []).push(s.beast);
const tot = Object.entries(hab.rarity_weights).filter(([r]) => rars[r]).reduce((a, [, w]) => a + (w as number), 0);
for (const [r, l] of Object.entries(rars)) for (const b of l) wild.push({ id: b, w: (hab.rarity_weights[r] / tot) / l.length });
const ADV: Record<string, string> = { beast_ph_01: "beast_ph_02", beast_ph_02: "beast_ph_03", beast_ph_03: "beast_ph_01" };
const cache = new Map<string, number>();
const rate = (pl: number, w: string, wl: number) => { const k = `${pl}|${w}|${wl}`; let v = cache.get(k); if (v === undefined) { v = simulate(data, { species: [starter], level: pl }, { species: [w], level: wl }, { runs, seed: 11, profileA: "elemental", profileB: "aggressive" }).rateA; cache.set(k, v); } return v; };
let seed = 99; const rnd = () => (seed = (Math.imul(seed, 1664525) + 1013904223)) >>> 0 | 0, u = () => ((seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 2 ** 32);
void rnd;
const enext = (l: number) => 20 + 6 * l * l;
const marks = [10, 30, 60, 100];
const snap: Record<number, { bc: number[]; spent: number[]; caps: number[]; owned: number[]; lvl: number[]; earned: number[]; wins: number[]; potions: number[] }> = {};
for (const m of marks) snap[m] = { bc: [], spent: [], caps: [], owned: [], lvl: [], earned: [], wins: [], potions: [] };
for (let a = 0; a < N; a++) {
  let lvl = 1, exp = 0, bc = 0, caps = START_CAPS, spent = 0, earned = 0, wins = 0; const owned = new Set<string>([starter]);
  for (let enc = 1; enc <= 100; enc++) {
    let w = wild[0]!.id, r = u(); for (const x of wild) { r -= x.w; if (r <= 0) { w = x.id; break; } }
    let wl = hab.level_range[0] + Math.floor(u() * (hab.level_range[1] - hab.level_range[0] + 1));
    if (enc >= 2 && enc <= 6) wl = 2 + Math.floor(u() * 2);
    if (enc === 1) { w = ADV[starter]!; wl = 2; }
    if (u() < rate(Math.min(lvl, 12), w, wl)) {
      wins++; exp += Math.floor(wl * yld(w) / 5); while (lvl < 30 && exp >= enext(lvl)) { exp -= enext(lvl); lvl++; }
      let captured = false;
      if (!owned.has(w) && caps > 0) for (let k = 0; k < 3 && caps > 0 && !captured; k++) { caps--; const ch = Math.max(5, Math.min(95, Math.floor(BASE[rar(w)]! * (200 - 60) / 100))); if (u() * 100 < ch) { captured = true; owned.add(w); } }
      if (!captured) { const g = Math.max(0, lvl - wl); const m = Math.max(25, Math.min(100, 100 - 10 * (g - 5))); const pay = Math.max(1, Math.floor(Math.floor(wl * BC_YIELD[rar(w)]! / 5) * (enc <= 6 ? 100 : m) / 100)); bc += pay; earned += pay; }
    }
    while (bc >= CAPSULE && caps < START_CAPS) { bc -= CAPSULE; caps++; spent += CAPSULE; }
    if (snap[enc]) { const s = snap[enc]!; s.bc.push(bc); s.spent.push(spent); s.caps.push(caps); s.owned.push(owned.size); s.lvl.push(lvl); s.earned.push(earned); s.wins.push(wins); s.potions.push(1); }
  }
}
const q = (a: number[], p: number) => [...a].sort((x, y) => x - y)[Math.min(a.length - 1, Math.floor(p * a.length))]!;
const f = (a: number[]) => `${q(a, 0.5)} (${q(a, 0.1)}–${q(a, 0.9)})`;
const L: string[] = [`Data \`${dataDir.replace(/.*Hiraya-Wildlands\//, "")}\` · starter ${starter} · ${N} simulated accounts · engine runs per cell ${runs}. Cells: median (10th–90th percentile).`, "",
  "| After N encounters | wins | Beast level | BC earned | BC spent on capsules | BC balance | capsules in stock | species owned (of 8, captured but untamed) |", "|--:|--:|--:|--:|--:|--:|--:|--:|"];
for (const m of marks) { const s = snap[m]!; L.push(`| ${m} | ${f(s.wins)} | ${f(s.lvl)} | ${f(s.earned)} | ${f(s.spent)} | ${f(s.bc)} | ${f(s.caps)} | ${f(s.owned)} |`); }
const out = L.join("\n") + "\n"; if (outFile) writeFileSync(outFile, out); else console.log(out);
