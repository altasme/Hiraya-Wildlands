// Who is the visitor? (D-ENG-067, director decision KI-ENG-060.) The API's per-address rate limits key on this, so it must not be forgeable.
// Behind a proxy we control (Cloudflare, or Caddy configured to set it) the proxy sets CF-Connecting-IP; nothing else a client can send is believed.
// Without that header, or without TRUST_PROXY, the real connection address is used. X-Forwarded-For is never read.

/** The client address for rate limiting. */
export function clientAddress(headers: Record<string, string | string[] | undefined>, socketAddress: string | undefined, trustProxy: boolean): string {
  if (trustProxy) {
    const cf = headers["cf-connecting-ip"];
    if (typeof cf === "string" && cf.trim() !== "" && cf.length <= 64) return cf.trim();
  }
  return socketAddress ?? "unknown";
}

/**
 * The key a rate limit counts under: an IPv4 address as it is, an IPv6 address by its /64 prefix (one household or one host holds a whole /64, so rotating
 * inside it must not give a fresh allowance), an IPv4-mapped IPv6 address as the IPv4 address. Anything that does not parse is used as written.
 */
export function addressBucket(ip: string): string {
  const raw = ip.trim().toLowerCase().replace(/%.*$/, "");
  const mapped = /^::ffff:(\d{1,3}(?:\.\d{1,3}){3})$/.exec(raw);
  if (mapped) return mapped[1]!;
  if (!raw.includes(":")) return raw;
  const halves = raw.split("::");
  if (halves.length > 2) return raw;
  const head = halves[0] === "" ? [] : halves[0]!.split(":");
  const tail = halves.length === 2 ? (halves[1] === "" ? [] : halves[1]!.split(":")) : [];
  const fill = halves.length === 2 ? 8 - head.length - tail.length : 0;
  const groups = [...head, ...Array<string>(Math.max(fill, 0)).fill("0"), ...tail];
  if (groups.length !== 8 || groups.some((g) => !/^[0-9a-f]{1,4}$/.test(g))) return raw;
  return groups.slice(0, 4).map((g) => g.padStart(4, "0")).join(":") + "::/64";
}
