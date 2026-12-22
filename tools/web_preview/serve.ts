// Local / staging web preview server (ENG). Serves the Godot Web export from build/web and, optionally, puts the game server behind
// the same origin: /api/* -> API upstream (prefix stripped, as Caddy does), /ws* -> realtime upstream (WebSocket upgrade piped).
// Usage: node tools/web_preview/serve.ts [--port 8080] [--dir build/web] [--api http://127.0.0.1:3000] [--ws http://127.0.0.1:3001]
// Client-supplied address headers (cf-connecting-ip, x-forwarded-*, x-real-ip, forwarded) are dropped and cf-connecting-ip is set to the real socket address, so the API's per-address
// rate limits (TRUST_PROXY=1) cannot be dodged by a visitor who reaches this server directly. Only behind the staging relay agent, which sets x-forwarded-for from Cloudflare,
// start with TRUST_FORWARDED=1 and --host 127.0.0.1.
// No game logic here; this is a dev tool only. It sets no cross-origin isolation headers because the export is single-threaded.
import { createServer, request as httpRequest, type IncomingMessage } from "node:http";
import { connect } from "node:net";
import { createReadStream, statSync } from "node:fs";
import { extname, join, normalize, resolve } from "node:path";

const argv = process.argv.slice(2);
const opt = (n: string, d: string): string => { const i = argv.indexOf(`--${n}`); return i >= 0 && argv[i + 1] ? argv[i + 1]! : d; };
const root = resolve(opt("dir", "build/web"));
const port = Number(opt("port", "8080"));
const api = new URL(opt("api", "http://127.0.0.1:3000"));
const ws = new URL(opt("ws", "http://127.0.0.1:3001"));
const trustForwarded = process.env["TRUST_FORWARDED"] === "1";
const host = opt("host", "0.0.0.0");
const ADDRESS_HEADERS = ["cf-connecting-ip", "x-forwarded-for", "x-forwarded-host", "x-forwarded-proto", "x-real-ip", "forwarded"];
function upstreamHeaders(req: IncomingMessage): Record<string, string | string[] | undefined> {
  if (trustForwarded) return req.headers;
  const h = { ...req.headers };
  for (const k of ADDRESS_HEADERS) delete h[k];
  h["cf-connecting-ip"] = req.socket.remoteAddress ?? "unknown";      // the one header the API believes (TRUST_PROXY=1)
  return h;
}
const TYPES: Record<string, string> = { ".html": "text/html", ".js": "text/javascript", ".wasm": "application/wasm", ".pck": "application/octet-stream", ".png": "image/png", ".json": "application/json" };

const server = createServer((req, res) => {
  const url = new URL(req.url ?? "/", "http://x");
  if (url.pathname.startsWith("/api/")) {
    const up = httpRequest({ host: api.hostname, port: api.port, method: req.method, path: url.pathname.slice(4) + url.search, headers: upstreamHeaders(req) }, (r) => { res.writeHead(r.statusCode ?? 502, r.headers); r.pipe(res); });
    up.on("error", () => { res.writeHead(502); res.end("api upstream down"); });
    req.pipe(up);
    return;
  }
  let file = join(root, normalize(url.pathname === "/" ? "/index.html" : url.pathname));
  if (!file.startsWith(root)) { res.writeHead(403); res.end(); return; }
  try { if (!statSync(file).isFile()) throw new Error(); } catch { res.writeHead(404); res.end("not found"); return; }
  res.writeHead(200, { "content-type": TYPES[extname(file)] ?? "application/octet-stream", "cache-control": "no-store" });
  createReadStream(file).pipe(res);
});
server.on("upgrade", (req, socket, head) => {
  if (!(req.url ?? "").startsWith("/ws")) { socket.destroy(); return; }
  const up = connect(Number(ws.port), ws.hostname, () => {
    up.write(`${req.method} ${req.url} HTTP/1.1\r\n` + Object.entries(upstreamHeaders(req)).map(([k, v]) => `${k}: ${String(v)}`).join("\r\n") + "\r\n\r\n");
    up.write(head); up.pipe(socket); socket.pipe(up);
  });
  up.on("error", () => socket.destroy()); socket.on("error", () => up.destroy());
});
server.listen(port, host, () => console.log(`web preview: http://localhost:${port}/  (static ${root}; /api -> ${api.origin}; /ws -> ${ws.origin})`));
