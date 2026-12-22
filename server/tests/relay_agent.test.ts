// ENG: the staging relay agent's gate (deploy/relay/agent.mjs): only /api and /ws paths, no traversal, and the visitor address comes only from Cloudflare's header.
import { describe, expect, it } from "vitest";
// @ts-expect-error plain ES module without types
import { allowed, localHeaders } from "../../deploy/relay/agent.mjs";

describe("relay agent", () => {
  it("serves only /api and /ws and refuses traversal and smuggling tricks", () => {
    for (const p of ["/api/health", "/api/auth/register", "/ws", "/ws?x=1", "/api/beasts?limit=2"]) expect(allowed(p), p).toBe(true);
    for (const p of ["/api/../x", "/api/%2e%2e/x", "/api/%2E%2E/x", "/api//x", "/api/a\\b", "/api/x\r\ny", "/index.html", "/apix", "/ws/../api/x", "/api/%2fx"]) expect(allowed(p), p).toBe(false);
  });
  it("sets x-forwarded-for from cf-connecting-ip only and rebuilds the length headers", () => {
    const h = localHeaders([["Content-Length", "999"], ["Transfer-Encoding", "chunked"], ["cf-connecting-ip", "1.2.3.4"], ["x-forwarded-for", "6.6.6.6"], ["x-real-ip", "7.7.7.7"], ["authorization", "Bearer t"], ["Proxy-Authorization", "x"]], 5);
    expect(h["x-forwarded-for"]).toBe("1.2.3.4");
    expect(h["content-length"]).toBe("5");
    expect(h["transfer-encoding"]).toBeUndefined();
    expect(h["x-real-ip"]).toBeUndefined();
    expect(h["proxy-authorization"]).toBeUndefined();
    expect(h["authorization"]).toBe("Bearer t");
    expect(localHeaders([["x-forwarded-for", "6.6.6.6"]], 0)["x-forwarded-for"]).toBeUndefined();   // a visitor-supplied value never survives
  });
});
