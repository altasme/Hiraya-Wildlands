// DES Warden policy probe (D-DES-101): does the D1 driver's PLAYER POLICY explain the Warden losses? Simulation on the real engine, read-only.
// "driver" = ENG's scripted player (client/src/world/d1_journey.gd `_pick`, ported from server/tests/d1_full_loop.test.ts): play the card with the highest
// printed power among legal actions (basic attack if none), target the lowest-HP legal target, never defend/switch. "aggressive" = the engine's expected-damage AI.
// "bot" = the server D1 bot (server/tests/d1_full_loop.test.ts): the same card choice but NO explicit target (the engine picks its default). Cards = defaultLoadout (first four unlocked), as the driver equips. Usage: node tools/des_check/warden_policy_probe.ts 03,08,01 [level=7] [runs=100]
import { join } from "node:path";
import { readFileSync } from "node:fs";
import { applyCommand, chooseCommand, createBattle, legalActions, stateRng, type BattleState, type Command, type RowName } from "../../server/packages/core/src/index.ts";
import { defaultLoadout, loadCombatData } from "../../server/packages/data/src/index.ts";
const dataDir = join(import.meta.dirname, "..", "..", "data");
const data = loadCombatData(dataDir);
const warden = JSON.parse(readFileSync(join(dataDir, "npcs/npc_ph_04.json"), "utf8")).roster as { beast: string; level: number }[];
const team = (process.argv[2] ?? "03,08,01").split(",").map((s) => `beast_ph_${s}`); const level = Number(process.argv[3] ?? 7); const runs = Number(process.argv[4] ?? 100);
const ROWS: RowName[] = ["front", "mid", "back"];
const setups = (sp: string[], lv: number[], p: string) => sp.map((s, i) => ({ uid: `${p}${i}`, speciesId: s, level: lv[i]!, cards: defaultLoadout(data, s, lv[i]!) }));
const form = (n: number, p: string) => Object.fromEntries(ROWS.slice(0, n).map((r, i) => [r, `${p}${i}`]));
function driverCommand(s: BattleState, explicitTarget = true): Command {
  const u = s.units[s.current!]!; const legal = legalActions(s, data);
  const low = (t: string[] | "auto") => (t === "auto" || !explicitTarget ? undefined : [...t].sort((a, b) => s.units[a]!.hp - s.units[b]!.hp)[0]);
  let best: (typeof legal)[number] | null = null;
  for (const a of legal) if (a.type === "card" && (!best || best.type !== "card" || data.cards[a.cardId]!.power > data.cards[best.cardId]!.power)) best = a;
  if (best && best.type === "card") { const tg = low(best.targets); return tg ? { type: "card", seq: s.seq, uid: u.uid, cardId: best.cardId, target: tg } : { type: "card", seq: s.seq, uid: u.uid, cardId: best.cardId }; }
  const ba = legal.find((a) => a.type === "basic_attack");
  if (ba && ba.type === "basic_attack") { const tg = low(ba.targets); return tg ? { type: "basic_attack", seq: s.seq, uid: u.uid, target: tg } : { type: "basic_attack", seq: s.seq, uid: u.uid }; }
  return { type: "defend", seq: s.seq, uid: u.uid };
}
function play(order: string[], policy: "driver" | "bot" | "aggressive", seed: number): { win: boolean; rounds: number } {
  let { state } = createBattle({ kind: "npc", seed, player: setups(order, order.map(() => level), "a"), enemy: setups(warden.map((r) => r.beast), warden.map((r) => r.level), "b"), playerFormation: form(order.length, "a"), enemyFormation: form(warden.length, "b") }, data);
  const rng = stateRng(state.rng);
  while (!state.result) {
    if (state.round > 80) return { win: false, rounds: 80 };
    const player = state.units[state.current!]!.side === "player";
    const cmd = player && (policy === "driver" || policy === "bot") ? driverCommand(state, policy === "driver") : chooseCommand(state, data, player ? "aggressive" : "elemental", rng);
    const r = applyCommand(state, cmd, data); if (!r.ok) throw new Error(`${r.code} ${r.message}`); state = r.state;
  }
  return { win: state.result.outcome === "victory", rounds: state.round };
}
const perms = (a: string[]): string[][] => a.length < 2 ? [a] : a.flatMap((x, i) => perms([...a.slice(0, i), ...a.slice(i + 1)]).map((p) => [x, ...p]));
console.log(`Warden policy probe (simulation): team ${team.map((b) => b.slice(-2)).join("+")} L${level} vs Warden ${warden.map((r) => r.beast.slice(-2)).join("/")} L${warden[0]!.level}, ${runs} runs per cell`);
console.log("formation | Godot driver policy (lowest-HP target) | server bot (default target) | engine 'aggressive' AI");
for (const o of perms(team)) {
  const cell = (p: "driver" | "bot" | "aggressive") => { let w = 0, r = 0; for (let i = 0; i < runs; i++) { const x = play(o, p, 7000 + i); if (x.win) w++; r += x.rounds; } return `${String((100 * w) / runs).padStart(3)} % (${(r / runs).toFixed(1)})`; };
  console.log(`${o.map((b) => b.slice(-2)).join("/")}  | ${cell("driver")} | ${cell("bot")} | ${cell("aggressive")}`);
}
