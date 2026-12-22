// Browser end-to-end journey for the hosted web build (D-ENG-069). It drives the REAL page in Chromium (software GL) against a real stack:
//   guest entry -> world loads -> walking -> wild encounter + confirmation -> battle (a card, then a capsule) -> capture -> Collection -> refresh and session recovery.
// The game is a Godot canvas, so there is nothing to select: the script presses keys and clicks fixed positions at a 1280x720 viewport, and judges every step by
// what the SERVER says (HTTP responses, WebSocket frames, and the account's Beasts and items read back through the API), never by pixels alone. Screenshots are saved as evidence.
//
//   BASE_URL=https://staging.example.com node tools/web_e2e/journey.mjs [--out documentation/review/web_e2e]
//
// Needs the `playwright` package (not a repository dependency: it is preinstalled in the ENG/CI containers; set PLAYWRIGHT_MODULE=/path/to/playwright to point at one).
// It creates one throwaway guest account on the target (guest registration limits apply; it never weakens them). Exit code 0 = every step passed.
import { createRequire } from "node:module";
import { mkdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const require = createRequire(import.meta.url);
const pw = (() => { for (const m of [process.env.PLAYWRIGHT_MODULE, "playwright", "/opt/node-tools/node_modules/playwright"]) { if (!m) continue; try { return require(m); } catch { /* next */ } } throw new Error("playwright not found; set PLAYWRIGHT_MODULE"); })();

const BASE = (process.env.BASE_URL ?? "http://localhost:8080").replace(/\/$/, "");
const outIdx = process.argv.indexOf("--out");
const OUT = outIdx > 0 ? process.argv[outIdx + 1] : "documentation/review/web_e2e";
mkdirSync(OUT, { recursive: true });

// 1280x720 layout (read off the screens; a layout change must update these):
const FIGHT = [404, 668];            // "Fight" on the formation screen (y 656-679 is inside the button on both the wild layout, 631-679, and the NPC layout, 656-704)
const LEAF_DART = [248, 650];        // the starter's first card in the battle bar
const CAPSULE = [584, 650];          // "Use Capsule (n)"
const CONTINUE = [80, 610];          // "Continue" on the battle result
const COLLECTION = [1152, 29];       // "Collection", top right of the full-window world (PT-04)
const results = [];
const step = (name, ok, detail = "") => { results.push({ name, ok, detail }); console.log(`${ok ? "PASS" : "FAIL"}  ${name}${detail ? "  - " + detail : ""}`); return ok; };

const browser = await pw.chromium.launch({ args: ["--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
const ctx = await browser.newContext({ viewport: { width: 1280, height: 720 } });
const page = await ctx.newPage();
const frames = [];      // received websocket messages, parsed
const http = [];        // "status METHOD path"
const errors = [];
page.on("websocket", (ws) => ws.on("framereceived", (f) => { try { frames.push(JSON.parse(String(f.payload))); } catch { /* ignore */ } }));
page.on("response", (r) => { if (r.url().includes("/api/")) http.push(`${r.status()} ${r.request().method()} ${r.url().split("/api")[1]}`); });
page.on("pageerror", (e) => errors.push(String(e).slice(0, 160)));
const shot = (n) => page.screenshot({ path: join(OUT, n + ".png") });
const wait = (ms) => page.waitForTimeout(ms);
const seen = (pred) => frames.some(pred);
async function until(pred, ms, every = 250) { const t = Date.now(); while (Date.now() - t < ms) { if (pred()) return true; await wait(every); } return pred(); }
const mark = () => frames.length;

let token = null;
page.on("request", (r) => { const a = r.headers()["authorization"]; if (a?.startsWith("Bearer ")) token = a.slice(7); });
async function api(path) { const r = await fetch(BASE + "/api" + path, { headers: { authorization: `Bearer ${token}` } }); return { status: r.status, json: await r.json() }; }

try {
  // 1. guest entry (no login screen, no credentials typed)
  await page.goto(BASE + "/", { waitUntil: "load" });
  const entered = await until(() => ["201 POST /auth/register", "201 POST /tamer", "201 POST /starters/claim"].every((h) => http.includes(h)), 90000, 500);
  step("guest entry: register, Tamer and free starter all 201", entered, http.filter((h) => !h.startsWith("200 GET /beasts")).slice(0, 4).join(", "));

  // 2. world loads over the realtime socket
  const world = await until(() => seen((m) => m.type === "world_state"), 30000);
  const ws0 = frames.find((m) => m.type === "world_state");
  const accountId = frames.find((m) => m.type === "auth_ok")?.accountId;
  step("world loads: websocket authenticated and world_state received", world && !!accountId, ws0 ? `region ${ws0.regionId} at (${ws0.x},${ws0.y}), ${ws0.npcs?.length} NPCs` : "");
  await wait(2000); await shot("01_world");
  const png = await page.screenshot();
  step("canvas is drawn (not a blank frame)", png.length > 20000, `${png.length} bytes`);

  // 3. movement: the server confirms steps (a position that changes)
  const before = mark();
  for (let i = 0; i < 4; i++) { await page.keyboard.press("ArrowDown"); await wait(320); }
  const moved = frames.slice(before).filter((m) => typeof m.y === "number" && m.type !== "world_state");
  step("movement: server accepted steps with a changing position", moved.length >= 2 && new Set(moved.map((m) => m.y)).size >= 2, `${moved.length} replies, y ${moved.map((m) => m.y).join(",")}`);

  // 4. walk into the forest until the server starts a wild encounter
  // With the town collision cover (D-DES-074, R-ENG-030) trees, water and the Tamer Center block, so the route is: from the movement step's
  // row 55 go west to x=40 (open ground), north to the clear forest lane y=46 (the west road, DES), then sweep west/east along that lane.
  // (Row 51 stays avoided: the first NPC Tamer there challenges anyone who walks along it.)
  for (let i = 0; i < 8; i++) { await page.keyboard.press("ArrowLeft"); await wait(300); }
  for (let i = 0; i < 9; i++) { await page.keyboard.press("ArrowUp"); await wait(300); }
  let n = 0;
  while (n < 600 && !seen((m) => m.type === "encounter_start")) {
    await page.keyboard.press(Math.floor(n / 12) % 2 === 0 ? "ArrowLeft" : "ArrowRight"); await wait(300); n++;   // 12 steps each way along y=46
  }
  const enc = frames.find((m) => m.type === "encounter_start");
  step("encounter: walking in the forest triggered a WILD encounter", !!enc && !!enc.wild, enc ? `after ${n} steps, ${enc.wild?.beast} in ${enc.habitat}` : `no encounter in ${n} steps`);
  await wait(2500); await shot("02_confirmation");

  // 5. confirmation, then the battle
  await page.mouse.click(...FIGHT);
  const fought = await until(() => seen((m) => m.type === "battle_events"), 20000);
  step("confirmation: Fight started the battle (battle_events received)", fought);
  await wait(4000); await shot("03_battle");

  // 6. battle: a card, then capsules until the server reports a capture (or the battle ends otherwise)
  const hasCapture = () => frames.some((m) => JSON.stringify(m).includes('"capture')) ;
  const ended = () => frames.some((m) => m.type === "battle_ended" || m.type === "battle_end" || (m.type === "battle_events" && JSON.stringify(m.events ?? []).includes("battle_end")));
  await page.mouse.click(...LEAF_DART); await wait(3500); await shot("04_after_card");
  const cardPlayed = seen((m) => m.type === "battle_events" && JSON.stringify(m.events).includes("card"));
  step("battle: a card was played and the server resolved the round", cardPlayed);
  let tries = 0;
  while (tries < 6 && !ended()) { await page.mouse.click(...CAPSULE); await wait(3500); tries++; }
  await shot("05_result");
  const capEvs = frames.filter((m) => m.type === "battle_events").map((m) => JSON.stringify(m.events)).filter((s) => /capture/i.test(s));
  const capEv = capEvs.find((s) => /"success":true/.test(s)) ?? capEvs[0];      // a capsule can fail; the journey passes when one attempt succeeds
  step("battle completes", ended() || hasCapture(), `${tries} capsule attempt(s)`);
  step("capture: the server recorded a captured Beast", !!capEv && /"success":true/.test(capEv), capEv ? capEv.slice(0, 120) : "no capture event");

  // 7. read the account back through the API: the starter, the captured Beast, the kit's items
  await wait(1500);
  const beasts = (await api("/beasts")).json.beasts ?? [];
  const captured = beasts.find((b) => b.state === "captured" || (b.obtainedVia && b.obtainedVia !== "starter"));
  step("server state: starter retained and a captured Beast exists", beasts.some((b) => b.obtainedVia === "starter") && !!captured, beasts.map((b) => `${b.speciesId}:${b.state}`).join(", "));

  // 8. Continue off the result, back in the world, then open the Collection screen
  await page.mouse.click(...CONTINUE); await wait(2500);
  await shot("06_after_result");
  const beastsReqs = () => http.filter((h) => h.endsWith("GET /beasts")).length;
  const b0 = beastsReqs();
  await page.mouse.click(...COLLECTION); await wait(3000);
  await shot("07_collection");
  step("collection: the Collection screen loaded the account's Beasts", beastsReqs() > b0, `GET /beasts x${beastsReqs() - b0} after opening`);

  // 9. refresh and session recovery: same account, no second registration, world comes back
  const regsBefore = http.filter((h) => h.includes("POST /auth/register")).length;
  frames.length = 0;
  await page.reload({ waitUntil: "load" });
  const back = await until(() => seen((m) => m.type === "world_state"), 60000, 500);
  const acc2 = frames.find((m) => m.type === "auth_ok")?.accountId;
  await wait(2000); await shot("08_after_refresh");
  step("refresh: session recovered (same account, no new registration, world restored)", back && acc2 === accountId && http.filter((h) => h.includes("POST /auth/register")).length === regsBefore, `account ${acc2 === accountId ? "same" : "DIFFERENT"}`);
} catch (e) {
  step("journey aborted", false, String(e).slice(0, 200));
} finally {
  step("no uncaught page errors", errors.length === 0, errors.slice(0, 2).join(" | "));
  writeFileSync(join(OUT, "results.json"), JSON.stringify({ base: BASE, at: new Date().toISOString(), results }, null, 2));
  await browser.close();
}
const failed = results.filter((r) => !r.ok);
console.log(`\n${results.length - failed.length}/${results.length} steps passed against ${BASE}`);
process.exit(failed.length ? 1 : 0);
