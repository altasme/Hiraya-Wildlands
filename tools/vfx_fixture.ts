// (FROZEN, see below.) Formerly wrote client/test/fixtures/vfx_sequence.json: the first visual validation battles (Mudhorn vs Sprigdeer) played on the REAL engine and
// data, recorded as the gateway sends them (per player command: events + view after). The Godot VFX demo plays it, and the tests replay it.
// Nothing here is invented: every event comes from applyCommand. It no longer regenerates the frozen file: node tools/vfx_fixture.ts --out <other file>
import { writeFileSync } from "node:fs";
import { join, resolve } from "node:path";
import { applyCommand, chooseCommand, createBattle, legalActions, stateRng, type BattleEvent, type BattleState, type Command } from "../server/packages/core/src/index.ts";
import { defaultLoadout, loadCombatData } from "../server/packages/data/src/index.ts";

const root = join(import.meta.dirname, "..");
const data = loadCombatData(join(root, "data"));
const view = (s: BattleState) => ({ id: "vfx_demo", kind: "wild", status: s.result ? "ended" : "active", seq: s.seq, state: s, legal: legalActions(s, data), result: s.result });
const unit = (uid: string, species: string, level: number, hp?: number, cards?: string[]) => ({ uid, speciesId: `beast_ph_${species}`, level, ...(hp === undefined ? {} : { hp }), cards: cards ?? defaultLoadout(data, `beast_ph_${species}`, level) });
const ROWS3 = ["front", "mid", "back"] as const;

type Step = { command: Command; events: BattleEvent[]; after: unknown };
type Script = (s: BattleState, n: number) => Command | null;

function play(name: string, seed: number, enemy: ReturnType<typeof unit>[], capsules: number, script: Script, players: ReturnType<typeof unit>[] = [unit("mud", "02", 14)]) {
  const { state: s0 } = createBattle({
    kind: "wild", seed, capsules, player: players, enemy,
    playerFormation: Object.fromEntries(players.map((p, i) => [ROWS3[i]!, p.uid])), enemyFormation: { front: enemy[0]!.uid, ...(enemy[1] ? { mid: enemy[1].uid } : {}) },
  }, data);
  let state = s0;
  const rng = stateRng(state.rng);
  const enemyTurns = (events: BattleEvent[]) => {
    while (!state.result && state.units[state.current!]!.side === "enemy") {
      const r = applyCommand(state, chooseCommand(state, data, "aggressive", rng), data);
      if (!r.ok) throw new Error(r.code);
      events.push(...r.events); state = r.state;
    }
  };
  const lead: BattleEvent[] = [];
  enemyTurns(lead);
  const first = view(state);
  const steps: Step[] = [];
  for (let n = 0; !state.result && n < 40; n++) {
    const cmd = script(state, n);
    if (!cmd) break;
    const events: BattleEvent[] = [];
    const r = applyCommand(state, cmd, data);
    if (!r.ok) throw new Error(`${name}: ${r.code}`);
    events.push(...r.events); state = r.state;
    enemyTurns(events);
    steps.push({ command: cmd, events, after: view(state) });
  }
  return { name, first, steps, outcome: state.result?.outcome ?? null, lead };
}

const target = (s: BattleState) => Object.values(s.units).find((u) => u.side === "enemy" && !u.fainted)!.uid;
const card = (id: string): Script => (s) => ({ type: "card", seq: s.seq, uid: s.current!, cardId: id, target: target(s) });
const basic: Script = (s) => ({ type: "basic_attack", seq: s.seq, uid: s.current!, target: target(s) });
const capsule: Script = (s) => ({ type: "capsule", seq: s.seq, uid: s.current!, target: target(s) });
const seq = (...list: Script[]): Script => (s, n) => list[n] ? list[n]!(s, n) : null;

// A: the physical, elemental, area and guard cases at full health. The foe's own turns (Leaf Dart etc.) come from the AI.
const A = play("Mudhorn vs Sprigdeer", 11, [unit("wild_a", "01", 12), unit("wild_b", "01", 12)], 0,
  seq(basic, card("card_horn_ram"), card("card_ground_stomp"), card("card_mud_guard"), basic));
// B: capture. Look for a seed where the first throw fails and the second succeeds, so both presentations are recorded.
let B: ReturnType<typeof play> | null = null;
for (let seed = 1; seed < 400 && !B; seed++) {
  const b = play("Capture", seed, [unit("wild_c", "01", 10, 3)], 3, seq(capsule, capsule, capsule));
  const caps = b.steps.flatMap((x) => x.events).filter((e) => e.type === "capture_attempt");
  if (b.outcome === "captured" && caps.length === 2 && caps[0] && !(caps[0] as { success: boolean }).success) B = b;
}
// C: the foe faints.
const C = play("Foe faints", 5, [unit("wild_d", "01", 10, 1)], 0, seq(basic));
// D: statuses for the DES re-review: Guard then Defend on the same Beast (both reductions at once), a poison tick, a stunned (skipped) turn and a
// player-side faint. Cards are given explicitly so the foes carry the status cards; everything else is the engine's own AI.
const D_PLAYER = [unit("mud", "02", 14, undefined, ["card_mud_guard", "card_horn_ram"]), unit("spr", "01", 12, 14)];
const D_ENEMY = [unit("wild_a", "03", 12, undefined, ["card_fang_strike", "card_venom_spit"]), unit("wild_b", "05", 12, undefined, ["card_shock_coil", "card_static_bite"])];
const dScript: Script = (s, n) => {
  const u = s.current!;
  if (u === "mud") { const k = Object.keys(s.units.mud!.statuses).includes("status_guard") ? 1 : 0; return k === 0 ? { type: "card", seq: s.seq, uid: u, cardId: "card_mud_guard", target: u } as Command : { type: "defend", seq: s.seq, uid: u }; }
  return { type: "basic_attack", seq: s.seq, uid: u, target: target(s) };
};
const kindsOf = (b: ReturnType<typeof play>) => b.steps.flatMap((x) => x.events);
let D: ReturnType<typeof play> | null = null;
for (let seed = 1; seed < 3000 && !D; seed++) {
  const d = play("Statuses", seed, D_ENEMY, 0, dScript, D_PLAYER);
  const ev = kindsOf(d);
  const defendThenHit = ev.some((e, i) => e.type === "defend" && ev.slice(i).some((x) => x.type === "damage" && (x as { uid: string }).uid === "mud"));
  const playerFaint = ev.some((e) => e.type === "faint" && ((e as { uid: string }).uid === "spr" || (e as { uid: string }).uid === "mud"));
  if (defendThenHit && playerFaint && ev.some((e) => e.type === "dot") && ev.some((e) => e.type === "turn_skipped") && ev.some((e) => e.type === "status_applied" && (e as { status: string }).status === "status_guard")) D = d;
}
// E: capture of one of two wild Beasts: the other one must leave.
let E: ReturnType<typeof play> | null = null;
for (let seed = 1; seed < 400 && !E; seed++) {
  const e = play("Capture, two wild Beasts", seed, [unit("wild_e", "01", 10, 3), unit("wild_f", "01", 10)], 3, seq(capsule, capsule, capsule));
  if (e.outcome === "captured") E = e;
}
// F: Empower with its turns: Hoodfang uses Rile Up, then attacks; the 2-turn status stays on screen across both turns.
const F = play("Empower", 3, [unit("wild_g", "01", 14)], 0, (s, n) => {
  const u = s.current!;
  if (n === 0) return { type: "card", seq: s.seq, uid: u, cardId: "card_rile_up", target: u } as Command;
  return n < 4 ? { type: "basic_attack", seq: s.seq, uid: u, target: target(s) } : null;
}, [unit("rile", "03", 14, undefined, ["card_rile_up", "card_venom_spit"])]);
// G: Slow applied in a real battle: Sparkeel's Murk Charge slows the foe for 2 turns, then it attacks; the foe's badge and the turn order show it.
const slowScript: Script = (s, n) => {
  const u = s.current!;
  if (n === 0) return { type: "card", seq: s.seq, uid: u, cardId: "card_murk_charge", target: target(s) } as Command;
  return n < 4 ? { type: "basic_attack", seq: s.seq, uid: u, target: target(s) } : null;
};
// the foe starts faster than Sparkeel; Slow must then change the turn order of the next round (the order bar shows the server's order)
let G: ReturnType<typeof play> | null = null;
for (let lvl = 14; lvl <= 30 && !G; lvl++) {
  const g = play("Slow", 4, [unit("wild_h", "01", lvl)], 0, slowScript, [unit("volt", "05", 14, undefined, ["card_murk_charge", "card_static_bite"])]);
  const orders = g.steps.flatMap((x) => x.events).filter((e) => e.type === "round_start").map((e) => (e as { order: string[] }).order);
  const first = g.lead.length || true;
  if (orders.length >= 2 && orders[0]![0] === "volt" && orders.some((o) => o[0] === "wild_h")) G = g;
}
if (!G) throw new Error("G: no seed where Slow changes the turn order");
if (!G.steps.flatMap((x) => x.events).some((e) => e.type === "status_applied" && (e as { status: string }).status === "status_slow")) throw new Error("G: no slow");
if (!F.steps.flatMap((x) => x.events).some((e) => e.type === "status_applied" && (e as { status: string }).status === "status_empower")) throw new Error("F: no empower");
if (!B || !D || !E) throw new Error(`no seed found (B ${!!B}, D ${!!D}, E ${!!E})`);
// client/test/fixtures/vfx_sequence.json is FROZEN review evidence (D-ENG-048): never write it. Give another path: node tools/vfx_fixture.ts --out <file>
const frozen = join(root, "client", "test", "fixtures", "vfx_sequence.json");
const outArg = process.argv.indexOf("--out");
const outFile = process.argv[outArg + 1];
if (outArg < 0 || !outFile) { console.error(`refused: ${frozen} is frozen VFX review evidence (D-ENG-048). Use --out <other file>.`); process.exit(1); }
const out = resolve(outFile);
if (out === frozen) { console.error(`refused: ${frozen} is frozen VFX review evidence (D-ENG-048).`); process.exit(1); }
const battles = [A, B, C, D, E, F, G].map(({ name, first, steps }) => ({ name, first, steps }));
writeFileSync(out, JSON.stringify({ comment: "Generated by tools/vfx_fixture.ts from the real engine. Do not edit by hand.", battles }));
const kinds = [...new Set(battles.flatMap((b) => b.steps.flatMap((s) => s.events.map((e) => e.type))))].sort().join(",");
console.log(`wrote ${out}: ${battles.map((b) => `${b.name} ${b.steps.length} steps`).join("; ")}; outcomes ${A.outcome}, ${B.outcome}, ${C.outcome}, ${D.outcome}, ${E.outcome}, ${F.outcome}, ${G.outcome}; kinds ${kinds}`);
