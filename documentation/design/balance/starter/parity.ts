// DES starter parity study (D-DES-040). Reads the REAL engine and a data directory; changes nothing.
// Run: node documentation/design/balance/starter/parity.ts [--data DIR] [--runs N] [--out FILE]
// Evidence only (PROPOSED values); not a decision. Wild pool = the real data/habitats/hab_dense_forest.json of the data dir.
import { readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { loadCombatData } from "../../../../server/packages/data/src/index.ts";
import { simulate } from "../../../../tools/balance_sim/sim.ts";

const arg = (n: string, d: string) => { const i = process.argv.indexOf(`--${n}`); return i > 0 ? process.argv[i + 1]! : d; };
const dataDir = arg("data", join(import.meta.dirname, "..", "..", "..", "..", "data"));
const runs = Number(arg("runs", "40"));
const outFile = arg("out", "");
const GUIDE = process.argv.includes("--guide");                       // package B: encounter 1 is the fixed advantage fight
const PROT = arg("prot", "").split(",").map(Number);                    // package C: --prot K,lo,hi (first K encounters use levels lo..hi)
const title = arg("title", "");
const data = loadCombatData(dataDir);
const hab = JSON.parse(readFileSync(join(dataDir, "habitats", arg("habitat", "hab_dense_forest") + ".json"), "utf8")) as { level_range: [number, number]; rarity_weights: Record<string, number>; species: { beast: string }[] };
const params = JSON.parse(readFileSync(join(dataDir, "combat", "params.json"), "utf8")) as { exp_to_next: { base: number; per_level_squared: number } };
const sp = (id: string) => JSON.parse(readFileSync(join(dataDir, "beasts", id + ".json"), "utf8")) as { rarity: string; exp_yield: number };
const STARTERS = ["beast_ph_01", "beast_ph_02", "beast_ph_03"];
const name = (id: string) => ({ "01": "Sprigdeer", "02": "Mudhorn", "03": "Hoodfang", "04": "Sailback", "05": "Sparkeel", "06": "Scalewall", "07": "Glimmerbat", "08": "Stinkbloom" } as Record<string, string>)[id.slice(-2)]!;

// pool weights: rarity first, then species (equal inside a rarity), then level uniform
const byRar: Record<string, string[]> = {};
for (const s of hab.species) (byRar[sp(s.beast).rarity] ??= []).push(s.beast);
const tot = Object.entries(hab.rarity_weights).filter(([r]) => byRar[r]).reduce((a, [, w]) => a + w, 0);
const speciesW: Record<string, number> = {};
for (const [r, list] of Object.entries(byRar)) for (const b of list) speciesW[b] = (hab.rarity_weights[r]! / tot) / list.length;
const levels: number[] = []; for (let l = hab.level_range[0]; l <= hab.level_range[1]; l++) levels.push(l);
const wild = Object.keys(speciesW);

const cache = new Map<string, number>();
function rate(team: string[], pl: number, w: string, wl: number): number {
  const k = `${team.join(",")}|${pl}|${w}|${wl}`;
  let v = cache.get(k);
  if (v === undefined) { v = simulate(data, { species: team, level: pl }, { species: [w], level: wl }, { runs, seed: 11, profileA: "elemental", profileB: "aggressive" }).rateA; cache.set(k, v); }
  return v;
}
const perms = (a: string[]): string[][] => a.length < 2 ? [a] : a.flatMap((x, i) => perms([...a.slice(0, i), ...a.slice(i + 1)]).map((p) => [x, ...p]));
/** mean over all formations of the team (free formation) */
const teamRate = (team: string[], pl: number, w: string, wl: number) => { const p = perms(team); return p.reduce((a, o) => a + rate(o, pl, w, wl), 0) / p.length; };
const poolRate = (team: string[], pl: number) => { let s = 0; for (const w of wild) for (const wl of levels) s += speciesW[w]! / levels.length * teamRate(team, pl, w, wl); return s; };

const L: string[] = [];
const pct = (x: number) => `${(100 * x).toFixed(0)}%`;
if (title) L.unshift(`## ${title}\n`);
L.push(`Data: \`${dataDir.replace(/.*Hiraya-Wildlands\//, "")}\` · pool ${hab.level_range.join("–")} · runs per cell ${runs} · player AI elemental, wild AI aggressive · full HP at the start of each fight\n`);

L.push("### T1. Pool-weighted win rate, one Beast alone (the new account), by the Beast's level");
L.push("| Starter | L1 | L2 | L3 | L4 | L5 | L6 |\n|---|--:|--:|--:|--:|--:|--:|");
for (const s of STARTERS) L.push(`| ${name(s)} | ${[1, 2, 3, 4, 5, 6].map((pl) => pct(poolRate([s], pl))).join(" | ")} |`);

L.push("\n### T2. Solo L1 starter against each forest species (mean over the pool levels)");
L.push(`| Starter | ${wild.map(name).join(" | ")} |\n|---|${wild.map(() => "--:").join("|")}|`);
for (const s of STARTERS) L.push(`| ${name(s)} | ${wild.map((w) => pct(levels.reduce((a, wl) => a + rate([s], 1, w, wl), 0) / levels.length)).join(" | ")} |`);

L.push("\n### T3. Solo L1 starter against wild level (mean over species by pool weight)");
L.push(`| Starter | ${levels.map((l) => "L" + l).join(" | ")} |\n|---|${levels.map(() => "--:").join("|")}|`);
for (const s of STARTERS) L.push(`| ${name(s)} | ${levels.map((wl) => pct(wild.reduce((a, w) => a + speciesW[w]! * rate([s], 1, w, wl), 0))).join(" | ")} |`);

// multi-Beast: starter + captured Common(s) (all at the same level: simplification)
const caps = ["beast_ph_01", "beast_ph_02", "beast_ph_03", "beast_ph_04"];
L.push("\n### T4. Multi-Beast teams (all Beasts at the same level; mean over formations and over the second/third Beast)");
L.push("| Starter | 2 Beasts L3 | 2 Beasts L5 | 3 Beasts L3 | 3 Beasts L5 |\n|---|--:|--:|--:|--:|");
for (const s of STARTERS) {
  const others = caps.filter((c) => c !== s);
  const two = (pl: number) => others.reduce((a, c) => a + poolRate([s, c], pl), 0) / others.length;
  const pairs: string[][] = []; for (let i = 0; i < others.length; i++) for (let j = i + 1; j < others.length; j++) pairs.push([others[i]!, others[j]!]);
  const three = (pl: number) => pairs.reduce((a, p) => a + poolRate([s, ...p], pl), 0) / pairs.length;
  L.push(`| ${name(s)} | ${pct(two(3))} | ${pct(two(5))} | ${pct(three(3))} | ${pct(three(5))} |`);
}

// campaign: encounters until levels (one attempt per encounter, loss = no EXP, flee modelled as a loss)
const expNext = (l: number) => params.exp_to_next.base + params.exp_to_next.per_level_squared * l * l;
function campaign(s: string, n = 600) {
  let seed = 12345; const rnd = () => (seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 2 ** 32;
  const ADV: Record<string, string> = { beast_ph_01: "beast_ph_02", beast_ph_02: "beast_ph_03", beast_ph_03: "beast_ph_01" };  // Flora beats Terra, Terra beats Venom, Venom beats Flora
  const pick = (enc: number) => { let r = rnd(), w = wild[0]!; for (const x of wild) { r -= speciesW[x]!; if (r <= 0) { w = x; break; } } let wl = levels[Math.floor(rnd() * levels.length)]!; if (PROT.length === 3 && enc <= PROT[0]!) wl = PROT[1]! + Math.floor(rnd() * (PROT[2]! - PROT[1]! + 1)); if (GUIDE && enc === 1) return [ADV[s]!, 2] as const; return [w, wl] as const; };
  const res = { l3: [] as number[], l5: [] as number[], l8: [] as number[], winFirst3: 0, lossesFirst10: 0, streak: 0 };
  for (let i = 0; i < n; i++) {
    let lvl = 1, exp = 0, enc = 0, st = 0, ms = 0, wins3 = 0, loss10 = 0; const got: Record<number, number> = {};
    while (enc < 400 && lvl < 8) {
      enc++; const [w, wl] = pick(enc); const pl = Math.min(lvl, 12);
      const win = rnd() < rate([s], pl, w, wl);
      if (win) { st = 0; exp += Math.floor(wl * sp(w).exp_yield / 5); while (lvl < 30 && exp >= expNext(lvl)) { exp -= expNext(lvl); lvl++; got[lvl] ??= enc; } if (enc <= 3) wins3++; }
      else { st++; ms = Math.max(ms, st); if (enc <= 10) loss10++; }
    }
    for (const [k, a] of [[3, res.l3], [5, res.l5], [8, res.l8]] as const) a.push(got[k] ?? 400);
    if (wins3 > 0) res.winFirst3++; res.lossesFirst10 += loss10; res.streak += ms;
  }
  const med = (a: number[]) => a.sort((x, y) => x - y)[Math.floor(a.length / 2)]!;
  return { l3: med(res.l3), l5: med(res.l5), l8: med(res.l8), winFirst3: res.winFirst3 / n, losses10: res.lossesFirst10 / n, streak: res.streak / n };
}
L.push("\n### T5. One-Beast campaign (every encounter fought once; loss or flee = no EXP; free recovery between fights; 600 simulated accounts)");
L.push("| Starter | median encounters to L3 | to L5 | to L8 | P(a win in first 3) | losses in first 10 | longest loss streak |\n|---|--:|--:|--:|--:|--:|--:|");
for (const s of STARTERS) { const c = campaign(s); L.push(`| ${name(s)} | ${c.l3} | ${c.l5} | ${c.l8} | ${pct(c.winFirst3)} | ${c.losses10.toFixed(1)} | ${c.streak.toFixed(1)} |`); }


// T6: Tamer battles with 1, 2 or 3 Beasts (all at the expected level; mean over compositions of the four Commons 01-04 and over formations)
const npcs = ["npc_ph_01", "npc_ph_02", "npc_ph_03", "npc_ph_04"].map((id) => JSON.parse(readFileSync(join(dataDir, "npcs", id + ".json"), "utf8")) as { name: string; roster: { beast: string; level: number }[]; ai_profile: string });
const exp = [4, 6, 8, 8];
const commons = ["beast_ph_01", "beast_ph_02", "beast_ph_03", "beast_ph_04"];
const subsets = (a: string[], k: number): string[][] => k === 0 ? [[]] : a.flatMap((x, i) => subsets(a.slice(i + 1), k - 1).map((r) => [x, ...r]));
L.push("\n### T6. Tamer battles: player win rate by party size (4 Commons 01–04 in all combinations and formations; player at the level in the header)");
L.push("| NPC (player level) | 1 Beast | 2 Beasts | 3 Beasts |\n|---|--:|--:|--:|");
npcs.forEach((n, i) => {
  const cells = [1, 2, 3].map((k) => { let t = 0, c = 0; for (const sub of subsets(commons, k)) for (const o of perms(sub)) { t += simulate(data, { species: o, level: exp[i]! }, { species: n.roster.map((r) => r.beast), level: n.roster[0]!.level }, { runs: Math.max(10, runs >> 1), seed: 7, profileA: "elemental", profileB: n.ai_profile as never }).rateA; c++; } return pct(t / c); });
  L.push(`| ${n.name.replace("PH_", "")} (L${exp[i]}) | ${cells.join(" | ")} |`);
});

// T7: the guided first fight (starter vs the species it has the element advantage over, wild L2) and the mirror-free identity cycle at equal level
const ADV2: Record<string, string> = { beast_ph_01: "beast_ph_02", beast_ph_02: "beast_ph_03", beast_ph_03: "beast_ph_01" };
L.push("\n### T7. Guided first fight: starter L1 vs its advantage species at wild L2 / L3, and the equal-level identity cycle (L3 vs L3)");
L.push("| Starter | guided opponent | L1 vs wild L2 | L1 vs wild L3 | vs advantage species, L3 v L3 | vs disadvantage species, L3 v L3 |\n|---|---|--:|--:|--:|--:|");
const DIS: Record<string, string> = { beast_ph_01: "beast_ph_03", beast_ph_02: "beast_ph_01", beast_ph_03: "beast_ph_02" };
for (const s of STARTERS) { const o = ADV2[s]!; L.push(`| ${name(s)} | ${name(o)} | ${pct(rate([s], 1, o, 2))} | ${pct(rate([s], 1, o, 3))} | ${pct(rate([s], 3, o, 3))} | ${pct(rate([s], 3, DIS[s]!, 3))} |`); }

const out = L.join("\n") + "\n";
if (outFile) writeFileSync(outFile, out); else console.log(out);
