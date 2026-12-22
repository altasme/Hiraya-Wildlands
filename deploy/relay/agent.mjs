// Server-side half of the staging relay (ENG, D-ENG-064). Runs next to the game server stack (here tools/web_preview/serve.ts on :8080, which proxies /api and /ws to the
// unchanged API and realtime services). Opens ONE outbound WebSocket to the relay Worker and answers its requests locally. Only /api and /ws paths are ever served.
// Usage: NODE_USE_ENV_PROXY=1 RELAY_URL=wss://<worker-host>/__relay/connect RELAY_KEY=... [LOCAL=127.0.0.1:8080] node deploy/relay/agent.mjs
import http from "node:http";
import WebSocket from "ws";
const URL_ = process.env.RELAY_URL, KEY = process.env.RELAY_KEY, LOCAL = process.env.LOCAL ?? "127.0.0.1:8080";
if (!URL_ || !KEY) { console.error("set RELAY_URL and RELAY_KEY"); process.exit(1); }
const [host, port] = LOCAL.split(":");
const CHUNK = 192 * 1024;
const allowed = (p) => p.startsWith("/api/") || p === "/ws" || p.startsWith("/ws/") || p.startsWith("/ws?");
const socks = new Map();
let attempt = 0;
function connect() {
  const ws = new WebSocket(`${URL_}?key=${encodeURIComponent(KEY)}`);
  const send = (o) => { if (ws.readyState === WebSocket.OPEN) ws.send(JSON.stringify(o)); };
  ws.on("open", () => { attempt = 0; console.log("relay: connected"); });
  ws.on("message", (raw) => {
    const m = JSON.parse(raw.toString());
    if (m.t === "req") handle(m, send);
    else if (m.t === "wsopen") openSock(m, send);
    else if (m.t === "wsmsg") socks.get(m.id)?.send(m.bin ? Buffer.from(m.d, "base64") : m.d);
    else if (m.t === "wsclose") { socks.get(m.id)?.close(); socks.delete(m.id); }
  });
  ws.on("close", () => { for (const s of socks.values()) s.close(); socks.clear(); console.log("relay: disconnected, retrying"); setTimeout(connect, Math.min(30000, 1000 * 2 ** attempt++)); });
  ws.on("error", (e) => console.log("relay: " + e.message));
}
function fail(m, send, status) {
  send({ t: "res", id: m.id, status, headers: [["content-type", "text/plain"]] });
  send({ t: "chunk", id: m.id, b: Buffer.from(status === 404 ? "not found" : "local server unavailable").toString("base64") });
  send({ t: "end", id: m.id });
}
function handle(m, send) {
  if (!allowed(m.path)) return fail(m, send, 404);
  const headers = Object.fromEntries(m.headers); headers.host = LOCAL; headers["accept-encoding"] = "identity";
  const req = http.request({ host, port, method: m.method, path: m.path, headers }, (res) => {
    const out = { ...res.headers };
    delete out["transfer-encoding"]; delete out["connection"];
    send({ t: "res", id: m.id, status: res.statusCode, headers: Object.entries(out).flatMap(([k, v]) => (Array.isArray(v) ? v.map((x) => [k, x]) : [[k, String(v)]])) });
    let buf = Buffer.alloc(0);
    res.on("data", (d) => { buf = Buffer.concat([buf, d]); while (buf.length >= CHUNK) { send({ t: "chunk", id: m.id, b: buf.subarray(0, CHUNK).toString("base64") }); buf = buf.subarray(CHUNK); } });
    res.on("end", () => { if (buf.length) send({ t: "chunk", id: m.id, b: buf.toString("base64") }); send({ t: "end", id: m.id }); });
  });
  req.on("error", () => fail(m, send, 502));
  if (m.body) req.write(Buffer.from(m.body, "base64"));
  req.end();
}
function openSock(m, send) {
  if (!allowed(m.path)) return send({ t: "wsclose", id: m.id });
  const s = new WebSocket(`ws://${LOCAL}${m.path}`);
  socks.set(m.id, s);
  s.on("message", (d, isBin) => send({ t: "wsmsg", id: m.id, bin: isBin, d: isBin ? Buffer.from(d).toString("base64") : d.toString() }));
  s.on("close", () => { if (socks.delete(m.id)) send({ t: "wsclose", id: m.id }); });
  s.on("error", () => s.close());
}
connect();
