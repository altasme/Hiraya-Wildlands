// Local playtest launcher (ENG, D-ENG-071). Runs inside the Windows playtest ZIP, started by START_GAME.bat / STOP_GAME.bat:
//   node launcher.mjs start | stop | status
// It sets up and starts a private, local-only copy of the game's own stack: PostgreSQL (first run: creates the database and applies the migrations), the API, the realtime
// gateway, and the small web server that serves the Godot Web build and puts /api and /ws on one address. Nothing listens beyond 127.0.0.1; no payment provider is
// configured beyond the sandbox stub and every payment/withdrawal/referral flag stays off. Progress lives in ../userdata and survives restarts.
// Layout (relative to this file):  ../web (export) ../runtime/node ../runtime/pgsql ../userdata (created)  ./server ./data ./node_modules ./serve.ts
// Test hooks (used by ENG on Linux, harmless on Windows): HIRAYA_PG_BIN (directory with initdb/pg_ctl), HIRAYA_NO_BROWSER=1.
import { spawn, spawnSync } from "node:child_process";
import { randomBytes } from "node:crypto";
import { closeSync, existsSync, mkdirSync, openSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { createServer } from "node:net";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";

const APP = dirname(fileURLToPath(import.meta.url));
const ROOT = resolve(APP, "..");
const USER = join(ROOT, "userdata");
const LOGS = join(USER, "logs");
const PGDATA = join(USER, "pgdata");
const CONFIG = join(USER, "config.json");
const RUN = join(USER, "run.json");
const WIN = process.platform === "win32";
const EXE = WIN ? ".exe" : "";
const PG_BIN = process.env["HIRAYA_PG_BIN"] ?? join(ROOT, "runtime", "pgsql", "bin");
const NODE = process.execPath;
const say = (s) => console.log(s);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

class Problem extends Error {}   // a message meant for the player

function loadConfig() {
  mkdirSync(LOGS, { recursive: true });
  if (!existsSync(CONFIG)) {
    const hex = (n) => randomBytes(n).toString("hex");
    writeFileSync(CONFIG, JSON.stringify({
      comment: "Created on first run. Local secrets for THIS copy of the game only. Ports can be changed here (stop the game first).",
      ports: { web: 18080, api: 18000, realtime: 18001, postgres: 15432 },
      ownerPassword: hex(16), appPassword: hex(16), tokenSecret: hex(32), sandboxSecret: hex(16),
    }, null, 2));
  }
  return JSON.parse(readFileSync(CONFIG, "utf8"));
}

function portFree(port) {
  return new Promise((res) => {
    const s = createServer();
    s.once("error", () => res(false));
    s.listen(port, "127.0.0.1", () => s.close(() => res(true)));
  });
}

function tool(name, args, opts = {}) {
  const r = spawnSync(join(PG_BIN, name + EXE), args, { encoding: "utf8", stdio: opts.stdio ?? ["ignore", "pipe", "pipe"], env: { ...process.env, ...(opts.env ?? {}) } });
  if (r.error) throw new Problem(`Could not run ${name}: ${r.error.message}. The runtime folder may be incomplete or blocked by antivirus.`);
  return r;
}

function readRun() { try { return JSON.parse(readFileSync(RUN, "utf8")); } catch { return null; } }
function alive(pid) { try { process.kill(pid, 0); return true; } catch { return false; } }
function killTree(pid) {
  if (!pid || !alive(pid)) return;
  if (WIN) spawnSync("taskkill", ["/PID", String(pid), "/T", "/F"], { stdio: "ignore" });
  else { try { process.kill(pid, "SIGTERM"); } catch { /* gone */ } }
}

async function httpOk(url) { try { const r = await fetch(url, { signal: AbortSignal.timeout(2000) }); return r.ok; } catch { return false; } }
async function waitFor(what, fn, ms) {
  const t = Date.now();
  while (Date.now() - t < ms) { if (await fn()) return; await sleep(500); }
  throw new Problem(`${what} did not become ready in ${Math.round(ms / 1000)} seconds. See the files in ${LOGS}.`);
}

function logFd(name) { return openSync(join(LOGS, name), "a"); }
function startChild(label, args, env, cwd) {
  const out = logFd(label + ".log");
  const child = spawn(NODE, args, { cwd, env: { ...process.env, ...env }, stdio: ["ignore", out, out], windowsHide: true });
  closeSync(out);
  child.on("exit", (code) => { if (!stopping) { say(`\n${label} stopped unexpectedly (exit ${code}). See ${join(LOGS, label + ".log")}.`); void shutdown(1); } });
  return child;
}

let stopping = false;
let children = [];
let cfg = null;

async function initDatabase() {
  if (existsSync(join(PGDATA, "PG_VERSION"))) return false;
  say("First run: creating the local database (about a minute)...");
  const pw = join(USER, "pwfile.tmp");
  writeFileSync(pw, cfg.ownerPassword + "\n");
  const r = tool("initdb", ["-D", PGDATA, "-U", "hiraya_owner", "--pwfile=" + pw, "--auth=scram-sha-256", "-E", "UTF8", "--locale=C"]);
  rmSync(pw, { force: true });
  if (r.status !== 0) {
    rmSync(PGDATA, { recursive: true, force: true });
    const text = (r.stderr || r.stdout || "").trim();
    if (/administrative permissions|root/i.test(text)) throw new Problem("PostgreSQL refuses to run with administrator rights. Close this window and start the game with a normal double-click (do NOT 'Run as administrator').");
    throw new Problem("Creating the database failed:\n" + text.slice(-600));
  }
  return true;
}

function startPostgres() {
  const r = tool("pg_ctl", ["start", "-D", PGDATA, "-w", "-t", "60", "-l", join(LOGS, "postgres.log"), "-o", `-p ${cfg.ports.postgres} -c listen_addresses=127.0.0.1`], { stdio: "ignore" });
  if (r.status !== 0) throw new Problem(`PostgreSQL did not start. See ${join(LOGS, "postgres.log")}. If it mentions a missing DLL (VCRUNTIME140 / MSVCP140), install the Microsoft "Visual C++ Redistributable 2015-2022 (x64)" and try again.`);
}

async function prepareDatabase() {
  const require = createRequire(join(APP, "package.json"));
  const pg = require("pg");
  const owner = (db) => `postgres://hiraya_owner:${cfg.ownerPassword}@127.0.0.1:${cfg.ports.postgres}/${db}`;
  const admin = new pg.Client({ connectionString: owner("postgres") });
  await admin.connect();
  try {
    if (!(await admin.query("SELECT 1 FROM pg_database WHERE datname = 'hiraya'")).rowCount) await admin.query("CREATE DATABASE hiraya");
    if (!(await admin.query("SELECT 1 FROM pg_roles WHERE rolname = 'hiraya_app'")).rowCount) await admin.query(`CREATE ROLE hiraya_app LOGIN PASSWORD '${cfg.appPassword}'`);
    else await admin.query(`ALTER ROLE hiraya_app PASSWORD '${cfg.appPassword}'`);
  } finally { await admin.end(); }
  const m = spawnSync(NODE, [join(APP, "server", "db", "migrate.ts")], { cwd: APP, env: { ...process.env, DATABASE_URL: owner("hiraya") }, encoding: "utf8" });
  if (m.status !== 0) throw new Problem("Applying the database migrations failed:\n" + String(m.stderr || m.stdout).slice(-600));
  say("Database ready: " + String(m.stdout).trim().split("\n").pop());
}

async function start() {
  const prior = readRun();
  cfg = loadConfig();
  if (prior && alive(prior.launcher)) {
    say(`The game is already running at http://127.0.0.1:${cfg.ports.web}/ (opening it again).`);
    openBrowser(`http://127.0.0.1:${cfg.ports.web}/`);
    return "already";
  }
  if (prior) { say("Cleaning up after an unclean shutdown..."); await stop(true); }
  say("HIRAYA WILDLANDS - local playtest prototype (not a production service; no payments, no accounts needed).");
  if (!existsSync(join(APP, "node_modules", "pg"))) throw new Problem("The package looks incomplete (app\\node_modules is missing). Extract the whole ZIP again.");
  for (const [name, port] of Object.entries(cfg.ports)) {
    if (!(await portFree(port)) && !(name === "postgres" && existsSync(join(PGDATA, "postmaster.pid")))) throw new Problem(`Port ${port} (${name}) is already used by another program. Close it, or change the port in ${CONFIG}, then start again.`);
  }
  await initDatabase();
  say("Starting the database...");
  startPostgres();
  await prepareDatabase();
  const db = `postgres://hiraya_app:${cfg.appPassword}@127.0.0.1:${cfg.ports.postgres}/hiraya`;
  // D1 DEMO build only (a DEMO_BUILD marker file stamped by build.sh when HIRAYA_DEMO_BUILD=1): the server-controlled demo taming switch (D-DES-080 option B) and the demo-only five-capsule
  // starter kit are turned on, in a non-production environment. Without the marker the package runs exactly as before (NODE_ENV=production, switch impossible). Payments stay OFF either way.
  const demo = existsSync(join(ROOT, "DEMO_BUILD"));
  const common = { DATABASE_URL: db, ACCESS_TOKEN_SECRET: cfg.tokenSecret, BIND_HOST: "127.0.0.1", PAYMENT_PROVIDER: "sandbox", SANDBOX_WEBHOOK_SECRET: cfg.sandboxSecret, NODE_ENV: demo ? "demo" : "production", SANDBOX_PAYMENTS: "", ...(demo ? { HIRAYA_ENV: "demo", DEMO_TAMING: "1" } : {}) };
  if (demo) say("DEMO BUILD: demo taming is ON (no payment, no reward) and the starter kit has 5 capsules. This switch is server-controlled and cannot be turned on in production.");
  say("Starting the game services...");
  children = [
    startChild("api", [join(APP, "server", "apps", "api", "src", "main.ts")], { ...common, PORT: String(cfg.ports.api) }, APP),
    startChild("realtime", [join(APP, "server", "apps", "realtime", "src", "main.ts")], { ...common, PORT: String(cfg.ports.realtime) }, APP),
    startChild("web", [join(APP, "serve.ts"), "--dir", join(ROOT, "web"), "--port", String(cfg.ports.web), "--host", "127.0.0.1", "--api", `http://127.0.0.1:${cfg.ports.api}`, "--ws", `http://127.0.0.1:${cfg.ports.realtime}`], {}, APP),
  ];
  writeFileSync(RUN, JSON.stringify({ launcher: process.pid, children: children.map((c) => c.pid), startedAt: new Date().toISOString() }));
  const base = `http://127.0.0.1:${cfg.ports.web}`;
  await waitFor("The game services", async () => (await httpOk(base + "/api/health")), 60000);
  await waitFor("The realtime service", async () => (await httpOk(`http://127.0.0.1:${cfg.ports.realtime}/health`)), 30000);
  say(`\nThe game is running at ${base}/`);
  say("Keep this window open while you play. To quit: press Ctrl+C here, close this window, or run STOP_GAME.bat.\n");
  openBrowser(base + "/");
  setInterval(() => { /* keep the launcher alive */ }, 1 << 30);
  return "running";
}

function openBrowser(url) {
  if (process.env["HIRAYA_NO_BROWSER"] === "1") return;
  try {
    if (WIN) spawn("cmd", ["/c", "start", "", url], { stdio: "ignore", detached: true, windowsHide: true }).unref();
    else spawn(process.platform === "darwin" ? "open" : "xdg-open", [url], { stdio: "ignore", detached: true }).unref();
  } catch { say(`Open this address in your browser: ${url}`); }
}

async function stop(quiet = false) {
  const run = readRun();
  cfg = cfg ?? (existsSync(CONFIG) ? JSON.parse(readFileSync(CONFIG, "utf8")) : null);
  if (run) { for (const pid of run.children ?? []) killTree(pid); }
  if (existsSync(join(PGDATA, "postmaster.pid"))) {
    if (!quiet) say("Stopping the database...");
    tool("pg_ctl", ["stop", "-D", PGDATA, "-m", "fast", "-w", "-t", "60"], { stdio: "ignore" });
  }
  rmSync(RUN, { force: true });
  if (run && run.launcher !== process.pid) killTree(run.launcher);
  if (!quiet) say("The game is stopped. Your progress is saved in " + USER);
}

async function shutdown(code) {
  if (stopping) return;
  stopping = true;
  say("\nShutting down...");
  for (const c of children) killTree(c.pid);
  try { await stop(); } catch (e) { say(String(e.message ?? e)); }
  process.exit(code);
}

async function status() {
  cfg = loadConfig();
  const run = readRun();
  say(run && alive(run.launcher) ? `running at http://127.0.0.1:${cfg.ports.web}/` : "not running");
}

const cmd = process.argv[2] ?? "start";
if (cmd === "start") for (const sig of ["SIGINT", "SIGTERM", "SIGHUP", "SIGBREAK"]) process.on(sig, () => void shutdown(0));
try {
  if (cmd === "start") { await start(); }
  else if (cmd === "stop") { await stop(); process.exit(0); }
  else if (cmd === "status") { await status(); process.exit(0); }
  else { say("usage: launcher.mjs start|stop|status"); process.exit(2); }
} catch (e) {
  say("\nCOULD NOT START THE GAME\n" + (e instanceof Problem ? e.message : (e?.stack ?? String(e))));
  stopping = true;
  for (const c of children) killTree(c.pid);
  try { if (existsSync(join(PGDATA, "postmaster.pid"))) tool("pg_ctl", ["stop", "-D", PGDATA, "-m", "fast", "-w", "-t", "30"], { stdio: "ignore" }); } catch { /* best effort */ }
  rmSync(RUN, { force: true });
  process.exit(1);
}
