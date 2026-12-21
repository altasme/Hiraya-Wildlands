// Hiraya Wildlands dev edge (ENG, D-ENG-017, PROPOSED). DEV ONLY: gives the Godot client a stable HTTPS URL
// and forwards to the Compose stack's Caddy proxy through a Cloudflare Tunnel. No game rules live here.
//   /api/*  -> ORIGIN_URL/api/*      /ws*  -> ORIGIN_URL/ws* (WebSocket upgrades pass through)
//   /health -> answered by the Worker itself (shows whether an origin is configured)
export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === "/health") {
      return Response.json({ service: "dev-edge", status: "ok", origin_configured: Boolean(env.ORIGIN_URL) });
    }
    if (!(url.pathname.startsWith("/api/") || url.pathname.startsWith("/ws"))) {
      return Response.json({ error: "not_found" }, { status: 404 });
    }
    if (!env.ORIGIN_URL) {
      return Response.json({ error: "origin_not_configured" }, { status: 503 });
    }
    const target = new URL(url.pathname + url.search, env.ORIGIN_URL);
    return fetch(new Request(target, request));
  },
};
