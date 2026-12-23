// Browser evidence for continuous movement and the walking animation (D-ENG-072). It drives the real page in Chromium, HOLDS each arrow key (keyboard.down ... keyboard.up,
// with the browser's own key auto-repeat disabled by playwright: only one keydown, like a real hold seen by Godot's non-echo events) and records what the SERVER answers:
//
//   BASE_URL=http://localhost:8080 node tools/web_e2e/held_movement.mjs [--out documentation/review/movement_fix]
//
// Judged by the server's frames (positions that follow one another, no too_fast refusals) and by saved screenshots: a strip of crops around the Tamer while walking in each
// direction, and an idle crop after each release. The crops are for a human to look at; the pass/fail lines never rely on pixels alone.
import { createRequire } from "node:module";
import { mkdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const require = createRequire(import.meta.url);
const pw = (() => { for (const m of [process.env.PLAYWRIGHT_MODULE, "playwright", "/opt/node-tools/node_modules/playwright"]) { if (!m) continue; try { return require(m); } catch { /* next */ } } throw new Error("playwright not found; set PLAYWRIGHT_MODULE"); })();
const BASE = (process.env.BASE_URL ?? "http://localhost:8080").replace(/\/$/, "");
const outIdx = process.argv.indexOf("--out");
const OUT = outIdx > 0 ? process.argv[outIdx + 1] : "documentation/review/movement_fix";
mkdirSync(OUT, { recursive: true });
const results = [];
const step = (name, ok, detail = "") => { results.push({ name, ok, detail }); console.log(`${ok ? "PASS" : "FAIL"}  ${name}${detail ? "  - " + detail : ""}`); return ok; };

const browser = await pw.chromium.launch({ args: ["--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
const page = await (await browser.newContext({ viewport: { width: 1280, height: 720 } })).newPage();
const frames = [];
const errors = [];
const sent = [];
page.on("websocket", (ws) => { ws.on("framereceived", (f) => { try { frames.push({ t: Date.now(), ...JSON.parse(String(f.payload)) }); } catch { /* ignore */ } }); ws.on("framesent", (f) => { try { const m = JSON.parse(String(f.payload)); if (m.type === "move_step") sent.push({ t: Date.now(), x: m.x, y: m.y }); } catch { /* ignore */ } }); });
page.on("pageerror", (e) => errors.push(String(e).slice(0, 160)));
const wait = (ms) => page.waitForTimeout(ms);
async function until(pred, ms) { const t = Date.now(); while (Date.now() - t < ms) { if (pred()) return true; await wait(200); } return pred(); }

const KEY = { up: "ArrowUp", down: "ArrowDown", left: "ArrowLeft", right: "ArrowRight" };
// Tamer crop: the map is 17x9 tiles starting at the window's top-left margin, the Tamer is in its centre tile (see WorldScene._build); read off the 1280x720 layout.
const CROP = { x: 270, y: 110, width: 240, height: 230 };
let n = 0;

try {
  await page.goto(BASE + "/", { waitUntil: "load" });
  step("world loads", await until(() => frames.some((m) => m.type === "world_state"), 90000));
  await wait(2500);
  const strips = {};
  // Layout v2 (D-DES-078): the spawn has no free 9-tile lines, so the holds run a 5 x 5 square of open tiles: first tap to its corner (46,50), then each hold is 1.3 s (5 steps) down, right, up, left.
  for (const k of ["ArrowUp", "ArrowLeft", "ArrowLeft"]) { await page.keyboard.press(k); await wait(330); }

  for (const dir of ["down", "right", "up", "left"]) {
    const m0 = sent.length;
    const r0 = frames.length;
    await page.keyboard.down(KEY[dir]);
    const shots = [];
    const t0 = Date.now();
    const NSHOTS = Number(process.env.SHOTS ?? 4);
    if (NSHOTS === 0) await wait(1300);
    for (let i = 0; i < NSHOTS; i++) { const ts = Date.now(); shots.push(await page.screenshot({ clip: CROP, timeout: 90000 })); console.log(`    screenshot ${dir} ${i}: ${Date.now() - ts} ms`); }
    const heldMs = Date.now() - t0;
    await page.keyboard.up(KEY[dir]);
    await wait(900);                                             // let the last step finish and the idle pose settle
    const idle = await page.screenshot({ clip: CROP });
    const reqs = sent.slice(m0);
    const replies = frames.slice(r0).filter((m) => m.type === "move_ok" || m.type === "move_reject");
    const rejects = replies.filter((m) => m.type === "move_reject");
    const gaps = reqs.slice(1).map((r, i) => r.t - reqs[i].t);
    const consecutive = reqs.every((r, i) => i === 0 || Math.abs(r.x - reqs[i - 1].x) + Math.abs(r.y - reqs[i - 1].y) === 1);
    step(`hold ${dir}: continuous steps while held (${(heldMs / 1000).toFixed(1)} s)`, reqs.length >= 3 && rejects.length === 0 && consecutive, `${reqs.length} requests, ${replies.length - rejects.length} accepted, ${rejects.length} refused${rejects[0] ? " (" + rejects[0].reason + ")" : ""}, gaps ms ${gaps.join(",")}`);
    step(`hold ${dir}: steps stop after release`, await (async () => { const k = sent.length; await wait(800); return sent.length === k; })());
    for (let i = 0; i < shots.length; i++) { writeFileSync(join(OUT, `walk_${dir}_${i}.png`), shots[i]); }
    writeFileSync(join(OUT, `idle_${dir}.png`), idle);
    strips[dir] = shots.length;
    n++;
  }
  // a tap must still move exactly one tile
  const s0 = sent.length;
  await page.keyboard.press("ArrowDown", { delay: 40 });
  await wait(900);
  step("tap: a short press moves exactly one tile", sent.length - s0 === 1, `${sent.length - s0} request(s)`);
  await page.screenshot({ path: join(OUT, "world_full.png") });
  step("no uncaught page errors", errors.length === 0, errors.join(" | "));
} catch (e) {
  step("script ran to the end", false, String(e).slice(0, 200));
}
writeFileSync(join(OUT, "results.json"), JSON.stringify({ base: BASE, at: new Date().toISOString(), results }, null, 1));
await browser.close();
const failed = results.filter((r) => !r.ok).length;
console.log(`\n${results.length - failed}/${results.length} steps passed`);
process.exit(failed ? 1 : 0);
