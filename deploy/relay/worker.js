// Hiraya Wildlands STAGING relay (ENG, D-ENG-064; the director approved it explicitly on 2026-12-22). TEMPORARY. Gives the browser prototype a public https origin for /api and /ws
// while the game server runs on a machine that cannot accept inbound connections (the ENG cloud container). The server host opens ONE outbound WebSocket to /__relay/connect
// (secret key); public requests for /api/* and /ws are forwarded over it to the unchanged local stack and the answer is streamed back. No game rules, no storage, no payment logic.
// cf-connecting-ip (set by Cloudflare, not forgeable by the visitor) is forwarded so the API's per-address rate limits (TRUST_PROXY=1) count each visitor, not the relay.
// Not a production edge: one agent, bodies are relayed as base64.
export class Relay {
  constructor(state, env) { this.env = env; this.agent = null; this.pending = new Map(); this.socks = new Map(); this.n = 0; }
  async fetch(request) {
    const url = new URL(request.url);
    if (url.pathname === "/__relay/connect") {
      const given = (request.headers.get("authorization") ?? "").replace(/^Bearer /, "");
      if (!same(given, this.env.RELAY_KEY ?? "")) return new Response("forbidden", { status: 403 });
      const pair = new WebSocketPair();
      const [client, server] = Object.values(pair);
      server.accept();
      this.attach(server);
      return new Response(null, { status: 101, webSocket: client });
    }
    if (url.pathname === "/__relay/status") return Response.json({ agent: this.agent !== null });
    if (!this.agent) return new Response(JSON.stringify({ error: "staging_offline", message: "The staging server is offline right now." }), { status: 503, headers: { "content-type": "application/json" } });
    return request.headers.get("Upgrade") === "websocket" ? this.openSocket(url, request.headers.get("cf-connecting-ip") ?? "") : this.http(request, url);
  }
  attach(server) {
    try { this.agent?.close(1000, "replaced"); } catch {}
    this.agent = server;
    server.addEventListener("message", (e) => { try { this.onAgent(JSON.parse(e.data)); } catch {} });
    const gone = () => {
      if (this.agent !== server) return;
      this.agent = null;
      for (const p of this.pending.values()) { try { p.ctrl?.close(); } catch {} p.resolve?.(new Response("The staging server went away.", { status: 502 })); }
      this.pending.clear();
      for (const s of this.socks.values()) { try { s.close(1011, "server offline"); } catch {} }
      this.socks.clear();
    };
    server.addEventListener("close", gone); server.addEventListener("error", gone);
  }
  async http(request, url) {
    const id = String(++this.n);
    let body = null;
    if (request.method !== "GET" && request.method !== "HEAD") {
      const buf = new Uint8Array(await request.arrayBuffer());
      if (buf.length > 16 * 1024) return new Response("request too large", { status: 413 });
      body = b64(buf);
    }
    const headers = [...request.headers].filter(([k]) => !["host", "connection", "upgrade", "origin", "referer", "content-length", "transfer-encoding", "te", "expect", "keep-alive", "trailer", "forwarded"].includes(k) && !k.startsWith("proxy-") && (!k.startsWith("cf-") || k === "cf-connecting-ip") && !k.startsWith("x-forwarded") && k !== "x-real-ip");
    return await new Promise((resolve) => {
      const timer = setTimeout(() => { this.pending.delete(id); resolve(new Response("The staging server did not answer in time.", { status: 504 })); }, 60000);
      this.pending.set(id, { resolve: (r) => { clearTimeout(timer); resolve(r); } });
      this.agent.send(JSON.stringify({ t: "req", id, method: request.method, path: url.pathname + url.search, headers, body }));
    });
  }
  openSocket(url, ip) {
    if (this.socks.size >= 50) return new Response("too many connections", { status: 503 });
    const id = "w" + String(++this.n);
    const pair = new WebSocketPair();
    const [client, server] = Object.values(pair);
    server.accept();
    this.socks.set(id, server);
    this.agent.send(JSON.stringify({ t: "wsopen", id, path: url.pathname + url.search, ip }));
    server.addEventListener("message", (e) => {
      if ((typeof e.data === "string" ? e.data.length : e.data.byteLength) > 64 * 1024) { try { server.close(1009, "message too big"); } catch {} return; }
      const bin = typeof e.data !== "string";
      try { this.agent?.send(JSON.stringify({ t: "wsmsg", id, bin, d: bin ? b64(new Uint8Array(e.data)) : e.data })); } catch {}
    });
    const done = () => { if (this.socks.delete(id)) try { this.agent?.send(JSON.stringify({ t: "wsclose", id })); } catch {} };
    server.addEventListener("close", done); server.addEventListener("error", done);
    return new Response(null, { status: 101, webSocket: client });
  }
  onAgent(m) {
    if (m.t === "res") {
      const p = this.pending.get(m.id); if (!p) return;
      const stream = new ReadableStream({ start: (c) => { p.ctrl = c; } });
      p.resolve(new Response(stream, { status: m.status, headers: m.headers.filter(([k]) => RESPONSE_HEADERS.has(String(k).toLowerCase())) }));
    } else if (m.t === "chunk") { this.pending.get(m.id)?.ctrl?.enqueue(unb64(m.b)); }
    else if (m.t === "end") { const p = this.pending.get(m.id); if (p) { try { p.ctrl?.close(); } catch {} this.pending.delete(m.id); } }
    else if (m.t === "wsmsg") { const s = this.socks.get(m.id); if (s) s.send(m.bin ? unb64(m.d) : m.d); }
    else if (m.t === "wsclose") { const s = this.socks.get(m.id); if (s) { this.socks.delete(m.id); try { s.close(1000, "closed"); } catch {} } }
  }
}
const RESPONSE_HEADERS = new Set(["content-type", "content-length", "cache-control", "etag", "retry-after", "www-authenticate", "location", "vary", "date"]);   // no set-cookie, no access-control-*
function same(a, b) { let d = a.length ^ b.length; for (let i = 0; i < Math.max(a.length, b.length); i++) d |= (a.charCodeAt(i) || 0) ^ (b.charCodeAt(i) || 0); return d === 0; }
function b64(u8) { let s = ""; for (let i = 0; i < u8.length; i += 8192) s += String.fromCharCode(...u8.subarray(i, i + 8192)); return btoa(s); }
function unb64(s) { const bin = atob(s); const u8 = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i); return u8; }
const TYPES = { html: "text/html; charset=utf-8", js: "text/javascript", wasm: "application/wasm", pck: "application/octet-stream", png: "image/png", json: "application/json" };
export default {
  async fetch(request, env) {
    const p = new URL(request.url).pathname;
    if (p.startsWith("/api/") || p === "/ws" || p.startsWith("/ws/") || p.startsWith("/__relay/")) {
      const o = request.headers.get("origin");
      if (o && !p.startsWith("/__relay/") && new URL(o).host !== new URL(request.url).host) return new Response("cross-origin request refused", { status: 403 });     // the game page and the API share one origin
      return env.RELAY.get(env.RELAY.idFromName("main")).fetch(request);
    }
    // the static Godot Web export lives in the R2 bucket ASSETS (Pages rejects the 30.7 MiB wasm); same origin as /api and /ws, so no CORS is needed
    if (request.method !== "GET" && request.method !== "HEAD") return new Response("method not allowed", { status: 405 });
    const key = p === "/" ? "index.html" : p.slice(1);
    const obj = await env.ASSETS.get(key);
    if (!obj) return new Response("not found", { status: 404 });
    const ext = key.split(".").pop();
    return new Response(request.method === "HEAD" ? null : obj.body, { headers: { "content-type": TYPES[ext] ?? "application/octet-stream", "content-length": String(obj.size), etag: obj.httpEtag, "cache-control": ext === "html" ? "no-cache" : /^\/b[0-9a-f]{10}\//.test(p) ? "public, max-age=31536000, immutable" : "public, max-age=3600" } });
  },
};
