// WebSocket gateway (ENG-010b): authenticates a connection, then relays battle commands to the BattleService and sends back
// the results. It holds no game state: a dropped connection loses nothing, the client resumes from the stored snapshot (CR-20).
import type { Server } from "node:http";
import { WebSocketServer, type WebSocket } from "ws";
import { BattleError, type BattleService } from "../../../packages/battle/src/index.ts";
import { WorldError, type WorldService } from "../../../packages/world/src/index.ts";
import { parseMessage } from "./protocol.ts";

export interface GatewayDeps {
  battles: BattleService;
  /** overworld movement and encounters (ENG-013b); without it the world messages answer `not_supported` */
  world?: WorldService;
  /** verifies the access token AND its live session; throws if invalid (AccountsService.authenticate) */
  authenticate(token: string): Promise<{ accountId: string }>;
  authTimeoutMs?: number;
  /** more messages than this in one second closes the connection */
  maxMessagesPerSecond?: number;
  pingIntervalMs?: number;
}
export interface Gateway { close(): Promise<void>; connections(): number }

export const CLOSE_REPLACED = 4001;
export const CLOSE_UNAUTHORIZED = 4003;

export function attachGateway(server: Server, deps: GatewayDeps): Gateway {
  const wss = new WebSocketServer({ server, path: "/ws", maxPayload: 16 * 1024 });
  const byAccount = new Map<string, WebSocket>();
  const authTimeout = deps.authTimeoutMs ?? 5000;
  const maxPerSecond = deps.maxMessagesPerSecond ?? 30;
  const alive = new WeakSet<WebSocket>();
  const ping = setInterval(() => {
    for (const ws of wss.clients) {
      if (!alive.has(ws)) { ws.terminate(); continue; }
      alive.delete(ws);
      ws.ping();
    }
  }, deps.pingIntervalMs ?? 30_000);
  ping.unref();

  wss.on("connection", (ws) => {
    let accountId: string | null = null;
    let busy: Promise<void> = Promise.resolve();   // one message at a time per connection, in order
    let windowStart = Date.now(), inWindow = 0;
    alive.add(ws);
    ws.on("pong", () => alive.add(ws));
    const send = (m: object) => { if (ws.readyState === ws.OPEN) ws.send(JSON.stringify(m)); };
    const timer = setTimeout(() => { if (!accountId) ws.close(CLOSE_UNAUTHORIZED, "auth timeout"); }, authTimeout);
    ws.on("close", () => { clearTimeout(timer); if (accountId && byAccount.get(accountId) === ws) byAccount.delete(accountId); });
    ws.on("error", () => ws.terminate());

    ws.on("message", (data, isBinary) => {
      const now = Date.now();
      if (now - windowStart >= 1000) { windowStart = now; inWindow = 0; }
      if (++inWindow > maxPerSecond) { ws.close(1008, "rate limit"); return; }
      if (isBinary) { send({ type: "error", ref: null, code: "invalid_message", message: "text frames only" }); return; }
      const msg = parseMessage(data.toString("utf8"));
      if ("error" in msg) { send({ type: "error", ref: null, code: msg.error, message: "bad message" }); return; }
      busy = busy.then(async () => {
        try {
          if (msg.type === "auth") {
            if (accountId) { send({ type: "error", ref: null, code: "already_authenticated", message: "already signed in" }); return; }
            let who;
            try { who = await deps.authenticate(msg.token); } catch { ws.close(CLOSE_UNAUTHORIZED, "unauthorized"); return; }
            const old = byAccount.get(who.accountId);
            if (old && old !== ws) old.close(CLOSE_REPLACED, "signed in elsewhere");
            byAccount.set(who.accountId, ws);
            accountId = who.accountId;
            clearTimeout(timer);
            send({ type: "auth_ok", accountId });
            return;
          }
          if (!accountId) { send({ type: "error", ref: msg.ref, code: "unauthorized", message: "send auth first" }); return; }
          if (msg.type === "battle_resume") {
            const view = await deps.battles.active(accountId);
            send(view ? { type: "battle_state", ref: msg.ref, view } : { type: "battle_none", ref: msg.ref });
            return;
          }
          if (msg.type === "world_resume" || msg.type === "move_step") {
            if (!deps.world) { send({ type: "error", ref: msg.ref, code: "not_supported", message: "the overworld is not enabled" }); return; }
            if (msg.type === "world_resume") { send({ type: "world_state", ref: msg.ref, ...(await deps.world.position(accountId)) }); return; }
            const r = await deps.world.step(accountId, msg.x, msg.y);
            if (r.type === "moved") send({ type: "move_ok", ref: msg.ref, x: r.x, y: r.y });
            else if (r.type === "rejected") send({ type: "move_reject", ref: msg.ref, reason: r.reason, x: r.x, y: r.y });
            else send({ type: "encounter_start", ref: msg.ref, x: r.x, y: r.y, habitat: r.habitat, cue: r.cue, battleId: r.battle.view.id, view: r.battle.view, events: r.battle.events });
            return;
          }
          const r = await deps.battles.command(accountId, msg.battleId, msg.command);
          send({ type: "battle_events", ref: msg.ref, battleId: msg.battleId, events: r.events, view: r.view });
        } catch (e) {
          const ref = msg.type === "auth" ? null : msg.ref;
          if (e instanceof BattleError || e instanceof WorldError) send({ type: "error", ref, code: e.code, message: e.message });
          else { console.error("realtime: unexpected error:", e); send({ type: "error", ref, code: "internal", message: "internal error" }); }
        }
      });
    });
  });

  return {
    connections: () => wss.clients.size,
    close: () => new Promise<void>((resolve) => {
      clearInterval(ping);
      for (const ws of wss.clients) ws.terminate();
      wss.close(() => resolve());
    }),
  };
}
