// DES (D-DES-041, KI-DES-044): how far does over-levelling compensate for owning fewer than 3 battle-ready Beasts?
// NPC rosters are read from data/npcs; player teams of 1, 2, 3 Beasts all at level L; best formation per team; AI elemental both sides.
// Run: [DATA_DIR=dir] node documentation/design/balance/npc/gate_party.ts [runs] [scale]
import { join } from "node:path";
import { readFileSync } from "node:fs";
import { loadCombatData } from "../../../../server/packages/data/src/index.ts";
import { simulate } from "../../../../tools/balance_sim/sim.ts";
const runs = Number(process.argv[2] ?? 8);
const scale = process.argv[3] === "scale"; // proposal S: the NPC brings only as many Beasts as the player brings (first N of the roster)
const dir = process.env.DATA_DIR ?? join(import.meta.dirname, "..", "..", "..", "..", "data");
const data = loadCombatData(dir);
const perms = (a: string[]): string[][] => a.length < 2 ? [a] : a.flatMap((x, i) => perms([...a.slice(0, i), ...a.slice(i + 1)]).map((p) => [x, ...p]));
const npcs = [1, 2, 3, 4].map((n) => JSON.parse(readFileSync(join(dir, "npcs", `npc_ph_0${n}.json`), "utf8")));
const id = (n: string) => `beast_ph_${n}`;
const starters = ["01", "02", "03"], extra = ["01", "02", "03", "04", "06", "08"];
// teams: size 1 = each starter; size 2 = starter + any other; size 3 = starter + two others (distinct)
const teams = (k: number): string[][] => {
  if (k === 1) return starters.map((s) => [s]);
  const out: string[][] = [];
  for (const s of starters) {
    if (k === 2) for (const x of extra) if (x !== s) out.push([s, x]);
    if (k === 3) for (const x of extra) for (const y of extra) if (x < y && x !== s && y !== s) out.push([s, x, y]);
  }
  return out;
};
console.log("| NPC (roster levels) | Beasts | player level → mean win % over teams (best formation each) |\n|---|--:|---|");
for (const n of npcs) {
  const ch = n.roster.map((r: { beast: string }) => r.beast.replace("beast_ph_", ""));
  const lv = n.roster[0].level;
  const levels = [lv - 2, lv - 1, lv, lv + 1, lv + 2, lv + 4, lv + 6].filter((l) => l >= 1);
  for (const k of [1, 2, 3]) {
    const cells: string[] = [];
    for (const pl of levels) {
      let tot = 0, c = 0;
      for (const t of teams(k)) {
        let best = 0;
        for (const o of perms(t)) best = Math.max(best, simulate(data, { species: o.map(id), level: pl }, { species: n.roster.slice(0, scale ? k : 3).map((r: { beast: string }) => r.beast), level: lv }, { runs, seed: 5, profileA: "elemental", profileB: n.ai_profile }).rateA);
        tot += best; c++;
      }
      cells.push(`L${pl}: ${(100 * tot / c).toFixed(0)}`);
    }
    console.log(`| ${n.name} (${ch.join("/")} L${lv}) | ${k} | ${cells.join(" · ")} |`);
  }
}
