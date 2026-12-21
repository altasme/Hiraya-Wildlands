# Client retry contract for battle commands (D-ENG-041, KI-ENG-045)

Applies to every client of the realtime service. Server: `BattleService.command`/`replayed`. Client: `RealtimeClient` (`send_command`, `retry_in_flight`).

1. Every `battle_command` carries `command.seq` = the `seq` of the last state the client has. The server applies a command only if `seq` is current.
2. The client keeps the last command **exactly as sent** (same `battleId`, same payload, same `seq`) until it is answered: `battle_events` for that battle, `battle_none`, or an `error` with the command's `ref`.
3. If the connection drops (or the reply is lost) the client **resends that identical payload**, once after re-authenticating. It never rebuilds the command and never takes a new `seq` for a retry.
4. The server then does one of:
   - the command had not arrived: it is applied and answered normally;
   - it had arrived (same `seq`, same content as the logged command): the server applies nothing, writes no log or settlement, and answers with the **original events** of that command and the **current** view. EXP, capture Beasts and NPC/POI state were settled once, in the original transaction (`battle_settlements`, migration 0015);
   - the `seq` was used by a different command, or is otherwise stale: `stale_command`; the client asks for a snapshot (`battle_resume`).
5. `battle_confirm` and `battle_cancel` are idempotent without a `seq`: a repeated confirm returns the battle that was started; a repeated cancel returns the same result.
6. Known limitation (KI-ENG-045): a client that omits `seq` gets no replay protection and no stale detection beyond the turn check. The replay returns the current view, not the view as it was at the time.

Tests: server `server/tests/battle_settlement.test.ts`, `server/tests/battle.test.ts`; client `client/test/realtime_client_test.gd` (retry after reconnect, reply clears it, refused command is not retried, payload is a copy).
