// Hiraya Wildlands browser staging (ENG, D-ENG-064). Same-origin proxy: the game page and its /api and /ws live on ONE https origin.
//   /api/*  and  /ws*  -> ORIGIN_URL (env var of the Pages project; the game server's reverse proxy, which strips /api)
//   everything else   -> the static Godot Web export
// No game rules, no secrets and no payment logic here. WebSocket upgrades pass through fetch().
export async function onRequest({ request, env, next }) {
  const url = new URL(request.url);
  if (url.pathname.startsWith("/api/") || url.pathname === "/ws" || url.pathname.startsWith("/ws/")) {
    if (!env.ORIGIN_URL) return Response.json({ error: "origin_not_configured" }, { status: 503 });
    return fetch(new Request(new URL(url.pathname + url.search, env.ORIGIN_URL), request));
  }
  return next();
}
