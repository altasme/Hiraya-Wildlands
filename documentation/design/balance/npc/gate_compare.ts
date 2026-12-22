// DES (D-DES-042, KI-DES-044): comparative study of ways to make NPC Tamers reachable with fewer than 3 owned battle-ready Beasts.
// Approaches: N none, S scaled enemy, L loaners (levels / compositions), H hybrids. Engine = server core, data = applied data/ (or DATA_DIR).
// Owned team: k = 1..3 Beasts at level P (starter + partners); loaners fill empty slots. Player picks the best of all formations. Player AI elemental, NPC AI from data.
// Run: [ONLY=N,S1,L1,L2] [DATA_DIR=dir] node documentation/design/balance/npc/gate_compare.ts [runs]
import { join } from "node:path";
import { readFileSync } from "node:fs";
import { applyCommand, chooseCommand, createBattle, stateRng, type RowName, type UnitSetup } from "../../../../server/packages/core/src/index.ts";
import { defaultLoadout, loadCombatData } from "../../../../server/packages/data/src/index.ts";
const runs = Number(process.argv[2] ?? 6);
const dir = process.env.DATA_DIR ?? join(import.meta.dirname, "..", "..", "..", "..", "data");
const data = loadCombatData(dir);
const npcs = [1, 2, 3, 4].map((n) => JSON.parse(readFileSync(join(dir, "npcs", `npc_ph_0${n}.json`), "utf8")));
const sp = (n: string) => `beast_ph_${n}`;
const STARTERS = ["01", "02", "03"], EXTRAS = ["01", "02", "03", "04", "06", "08"], ROWS: RowName[] = ["front", "mid", "back"];
const perms = <T,>(a: T[]): T[][] => a.length < 2 ? [a] : a.flatMap((x, i) => perms([...a.slice(0, i), ...a.slice(i + 1)]).map((p) => [x, ...p]));
type U = { sp: string; lv: number };
const setup = (u: U[], p: string): UnitSetup[] => u.map((x, i) => ({ uid: `${p}${i}`, speciesId: x.sp, level: x.lv, cards: defaultLoadout(data, x.sp, x.lv) }));
const form = (n: number, p: string) => Object.fromEntries(ROWS.slice(0, n).map((r, i) => [r, `${p}${i}`]));
function play(a: U[], b: U[], profB: string, seed: number): number {
  let state = createBattle({ kind: "npc", seed, player: setup(a, "a"), enemy: setup(b, "b"), playerFormation: form(a.length, "a"), enemyFormation: form(b.length, "b") }, data).state;
  const rng = stateRng(state.rng);
  while (!state.result) {
    if (state.round > 60) return 0.5;
    const r = applyCommand(state, chooseCommand(state, data, state.units[state.current!]!.side === "player" ? "elemental" : (profB as never), rng), data);
    if (!r.ok) throw new Error(r.code);
    state = r.state;
  }
  return state.result.outcome === "victory" ? 1 : 0;
}
interface Approach { id: string; label: string; enemyN: (k: number) => number; fillTo: (k: number) => number; off: number; comp: "starters" | "commons"; capAtNpc: boolean }
const full = (k: number) => 3;
const A: Approach[] = [
  { id: "N", label: "N. No help (current rule)", enemyN: full, fillTo: (k) => k, off: 0, comp: "starters", capAtNpc: false },
  { id: "S1", label: "S1. Scaled: Tamer brings as many Beasts as the player owns", enemyN: (k) => k, fillTo: (k) => k, off: 0, comp: "starters", capAtNpc: false },
    { id: "L1", label: "L1. Loaners to 3, level P-1, unpicked starters (the 2026-12-21 proposal)", enemyN: full, fillTo: () => 3, off: 1, comp: "starters", capAtNpc: false },
  { id: "L2", label: "L2. Loaners to 3, level P-2, unpicked starters", enemyN: full, fillTo: () => 3, off: 2, comp: "starters", capAtNpc: false },
  { id: "L3", label: "L3. Loaners to 3, level P-3, unpicked starters", enemyN: full, fillTo: () => 3, off: 3, comp: "starters", capAtNpc: false },
  { id: "L4", label: "L4. Loaners to 3, level P-2, commons 04/06/08 (not starters)", enemyN: full, fillTo: () => 3, off: 2, comp: "commons", capAtNpc: false },
  { id: "L5", label: "L5. Loaners to 3, level P-2 and never above NPC level - 2", enemyN: full, fillTo: () => 3, off: 2, comp: "starters", capAtNpc: true },
  { id: "H4", label: "H4. Hybrid: loaners to 2 at P-1, Tamer keeps its full roster (a lone Beast must still be strong)", enemyN: full, fillTo: (k) => Math.max(k, 2), off: 1, comp: "starters", capAtNpc: false },
  { id: "H1", label: "H1. Hybrid lite: owned<3 -> loaners to 2 at P-1 and Tamer brings its first 2; owned 3 -> full fight", enemyN: (k) => (k < 3 ? 2 : 3), fillTo: (k) => (k < 3 ? 2 : 3), off: 1, comp: "starters", capAtNpc: false },
  { id: "H2", label: "H2. Hybrid: loaners to 3 at P-2 and Tamer brings owned+1 (max 3)", enemyN: (k) => Math.min(3, k + 1), fillTo: () => 3, off: 2, comp: "starters", capAtNpc: false },
  { id: "H3", label: "H3. Hybrid: loaners to 3 at P-3 and Tamer brings owned+1 (max 3)", enemyN: (k) => Math.min(3, k + 1), fillTo: () => 3, off: 3, comp: "starters", capAtNpc: false },
];
const partnersOf = (s: string, k: number): string[][] => {
  const rest = EXTRAS.filter((x) => x !== s);
  if (k === 1) return [[]];
  if (k === 2) return rest.map((x) => [x]);
  const o: string[][] = []; for (let i = 0; i < rest.length; i++) for (let j = i + 1; j < rest.length; j++) o.push([rest[i]!, rest[j]!]); return o;
};
type R = { best: number; mean: number };
const cache = new Map<string, R>();
function rate(ap: Approach, n: (typeof npcs)[number], k: number, s: string, P: number): R {
  const L = n.roster[0].level, en = ap.enemyN(k);
  const key = `${ap.fillTo(k) === k ? "k" : ap.fillTo(k)}|${ap.off}|${ap.comp}|${ap.capAtNpc}|${en}|${n.id}|${k}|${s}|${P}`;
  if (cache.has(key)) return cache.get(key)!;
  const enemy: U[] = n.roster.slice(0, en).map((r: { beast: string; level: number }) => ({ sp: r.beast, lv: r.level }));
  let tot = 0, totMean = 0, c = 0;
  for (const par of partnersOf(s, k)) {
    const team: U[] = [s, ...par].map((x) => ({ sp: sp(x), lv: P }));
    const pool = ap.comp === "starters" ? [...STARTERS, "04", "06", "08"] : ["04", "06", "08"];
    let lvl = Math.max(1, P - ap.off); if (ap.capAtNpc) lvl = Math.min(lvl, Math.max(1, L - 2));
    for (const x of pool) { if (team.length >= ap.fillTo(k)) break; if (!team.some((u) => u.sp === sp(x))) team.push({ sp: sp(x), lv: lvl }); }
    let best = 0, sum = 0, np = 0;
    for (const o of perms(team)) { let w = 0; for (let i = 0; i < runs; i++) w += play(o, enemy, n.ai_profile, 1000 + i); best = Math.max(best, w / runs); sum += w / runs; np++; }
    tot += best; totMean += sum / np; c++;
  }
  const v = { best: tot / c, mean: totMean / c }; cache.set(key, v); return v;
}
console.log(`Engine runs per formation: ${runs}. P = level of every owned Beast. Cells: best/mean = player win % with the BEST formation / averaged over ALL formations (a player who does not optimise); both averaged over partner teams. Columns: mean over the three starters at P = NPC level -1, 0, +1, +2, then the three starters separately at P = NPC level.\n`);
const only = process.env.ONLY?.split(",");
for (const ap of A) {
  if (only && !only.includes(ap.id)) continue;
  console.log(`### ${ap.label}\n| NPC | owned | NPC-1 | NPC | NPC+1 | NPC+2 | Sprigdeer at NPC | Mudhorn at NPC | Hoodfang at NPC |\n|---|--:|--:|--:|--:|--:|--:|--:|--:|`);
  for (const n of npcs) for (const k of [1, 2, 3]) {
    const L = n.roster[0].level;
    const f = (r: R[]) => `${(100 * r.reduce((t, x) => t + x.best, 0) / r.length).toFixed(0)}/${(100 * r.reduce((t, x) => t + x.mean, 0) / r.length).toFixed(0)}`;
    const m = [-1, 0, 1, 2].map((d) => f(STARTERS.map((s) => rate(ap, n, k, s, L + d))));
    const per = STARTERS.map((s) => f([rate(ap, n, k, s, L)]));
    console.log(`| ${n.name} (L${L}) | ${k} | ${m.join(" | ")} | ${per.join(" | ")} |`);
  }
  console.log("");
}
