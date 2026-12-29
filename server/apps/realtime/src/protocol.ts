// Realtime message protocol, JSON text frames (ENG-010b). The client sends only commands; the server answers with results.
//   client -> server  {type:"auth", token}                      first message, within 5 s
//                     {type:"battle_resume", ref?}              current battle snapshot, or battle_none
//                     {type:"battle_command", ref?, battleId, command}
//                     {type:"world_resume", ref?}               saved position (after login or a battle)
//                     {type:"move_step", ref?, x, y}            the tile the Tamer moved to (ENG-013b)
//                     {type:"npc_interact", ref?, npcId}        talk to an NPC Tamer (ENG-014)
//                     {type:"poi_interact", ref?, poiId}        investigate a discovery point (ENG-014)
//   server -> client  {type:"auth_ok", accountId}
//                     {type:"battle_none", ref}
//                     {type:"battle_state", ref, view}          snapshot incl. legal actions
//                     {type:"battle_events", ref, battleId, events, view}
//                     {type:"world_state", ref, regionId, x, y, serverTimeMs, npcs[{id,x,y,facing,available,reason?,retryAtMs?}], pois[{id,x,y,available,reason?,retryAtMs?}]}
//                     {type:"move_ok", ref, x, y}
//                     {type:"move_reject", ref, reason, x, y}   the server's own position: the client snaps back to it
//                     {type:"encounter_start", ref, source:"habitat", x, y, habitat, cue, wild, battleId, view, events}
//                     {type:"encounter_start", ref, source:"npc_sight"|"npc", npcId, x?, y?, battleId, view, events}   (x, y: sight only)
//                     {type:"encounter_start", ref, source:"poi", poiId, wild, battleId, view, events}
//                     {type:"error", ref, code, message}
// `ref` is any string up to 64 characters; the server echoes it so the client can match replies.
import type { Command, RowName } from "../../../packages/core/src/index.ts";

export type ClientMessage =
  | { type: "auth"; token: string }
  | { type: "battle_resume"; ref: string | null }
  | { type: "battle_command"; ref: string | null; battleId: string; command: Command }
  /** Confirms the formation for a battle in setup (optionally the one chosen for this battle) and locks it; cancels a battle that has not started. */
  | { type: "battle_confirm"; ref: string | null; battleId: string; formation?: Partial<Record<RowName, string | null>> }
  /** Opens the pre-battle confirmation for a pending encounter (same encounter id; idempotent). */
  | { type: "battle_open"; ref: string | null; battleId: string }
  | { type: "battle_cancel"; ref: string | null; battleId: string }
  | { type: "world_resume"; ref: string | null }
  | { type: "move_step"; ref: string | null; x: number; y: number }
  | { type: "npc_interact"; ref: string | null; npcId: string }
  | { type: "poi_interact"; ref: string | null; poiId: string };

const isObj = (v: unknown): v is Record<string, unknown> => typeof v === "object" && v !== null && !Array.isArray(v);
const str = (v: unknown, max = 64): v is string => typeof v === "string" && v.length > 0 && v.length <= max;
const ROW_NAMES: readonly string[] = ["front", "mid", "back"];

/** Strict command parser: only known fields survive, so nothing else reaches the engine. Null if malformed. */
export function parseCommand(raw: unknown): Command | null {
  if (!isObj(raw) || typeof raw["seq"] !== "number" || !Number.isSafeInteger(raw["seq"]) || raw["seq"] < 0 || !str(raw["uid"])) return null;
  const seq = raw["seq"], uid = raw["uid"];
  const target = raw["target"];
  if (target !== undefined && !str(target)) return null;
  switch (raw["type"]) {
    case "card": return str(raw["cardId"]) ? (target === undefined ? { type: "card", seq, uid, cardId: raw["cardId"] } : { type: "card", seq, uid, cardId: raw["cardId"], target }) : null;
    case "wait": return { type: "wait", seq, uid };
    case "end_turn": return { type: "end_turn", seq, uid };   // accepted by the engine only in battles created with the opt-in combo test rules
    case "switch": return str(raw["reserveUid"]) ? { type: "switch", seq, uid, reserveUid: raw["reserveUid"] } : null;
    case "reposition": return typeof raw["toRow"] === "string" && ROW_NAMES.includes(raw["toRow"]) ? { type: "reposition", seq, uid, toRow: raw["toRow"] as RowName } : null;
    case "capsule": return str(target) ? { type: "capsule", seq, uid, target } : null;
    case "flee": return { type: "flee", seq, uid };
    default: return null;
  }
}

/** Parses one text frame. Returns the message, or an error code. */
export function parseMessage(text: string): ClientMessage | { error: string } {
  let j: unknown;
  try { j = JSON.parse(text); } catch { return { error: "invalid_json" }; }
  if (!isObj(j)) return { error: "invalid_message" };
  const ref = j["ref"] === undefined ? null : str(j["ref"]) ? j["ref"] : undefined;
  if (ref === undefined) return { error: "invalid_message" };
  switch (j["type"]) {
    case "auth": return str(j["token"], 2048) ? { type: "auth", token: j["token"] } : { error: "invalid_message" };
    case "battle_resume": return { type: "battle_resume", ref };
    case "battle_command": {
      const command = parseCommand(j["command"]);
      return str(j["battleId"]) && command ? { type: "battle_command", ref, battleId: j["battleId"], command } : { error: "invalid_command" };
    }
    case "battle_confirm": {
      if (!str(j["battleId"])) return { error: "invalid_message" };
      const f = j["formation"];
      if (f === undefined) return { type: "battle_confirm", ref, battleId: j["battleId"] };
      if (typeof f !== "object" || f === null || Array.isArray(f)) return { error: "invalid_message" };
      const out: Partial<Record<RowName, string | null>> = {};
      for (const [k, v] of Object.entries(f)) { if (!ROW_NAMES.includes(k) || !(v === null || str(v))) return { error: "invalid_message" }; out[k as RowName] = v as string | null; }
      return { type: "battle_confirm", ref, battleId: j["battleId"], formation: out };
    }
    case "battle_open": return str(j["battleId"]) ? { type: "battle_open", ref, battleId: j["battleId"] } : { error: "invalid_message" };
    case "battle_cancel": return str(j["battleId"]) ? { type: "battle_cancel", ref, battleId: j["battleId"] } : { error: "invalid_message" };
    case "world_resume": return { type: "world_resume", ref };
    case "move_step": {
      const x = j["x"], y = j["y"];
      return typeof x === "number" && typeof y === "number" && Number.isSafeInteger(x) && Number.isSafeInteger(y) ? { type: "move_step", ref, x, y } : { error: "invalid_message" };
    }
    case "npc_interact": return str(j["npcId"]) ? { type: "npc_interact", ref, npcId: j["npcId"] } : { error: "invalid_message" };
    case "poi_interact": return str(j["poiId"]) ? { type: "poi_interact", ref, poiId: j["poiId"] } : { error: "invalid_message" };
    default: return { error: "unknown_type" };
  }
}
