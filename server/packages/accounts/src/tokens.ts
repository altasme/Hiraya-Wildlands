// Tokens (ENG-006a, D-ENG-019 PROPOSED). Access token: short-lived, HMAC-SHA256 signed, carries the session id.
// Refresh token: 32 random bytes; only its SHA-256 is stored (sessions.token_hash), rotated on every use.
import { createHash, createHmac, randomBytes, timingSafeEqual } from "node:crypto";

export const ACCESS_TTL_SECONDS = 15 * 60;
export const REFRESH_TTL_SECONDS = 30 * 24 * 3600;

export interface AccessClaims { sid: string; aid: string; exp: number }

const b64 = (b: Buffer | string) => Buffer.from(b).toString("base64url");
const mac = (secret: string, data: string) => createHmac("sha256", secret).update(data).digest();

export function signAccessToken(c: AccessClaims, secret: string): string {
  const body = b64(JSON.stringify(c));
  return `v1.${body}.${b64(mac(secret, `v1.${body}`))}`;
}

/** Returns the claims, or null if the token is malformed, forged or expired. */
export function verifyAccessToken(token: string, secret: string, nowSeconds: number): AccessClaims | null {
  const parts = token.split(".");
  if (parts.length !== 3 || parts[0] !== "v1") return null;
  const want = mac(secret, `v1.${parts[1]}`);
  const got = Buffer.from(parts[2]!, "base64url");
  if (got.length !== want.length || !timingSafeEqual(got, want)) return null;
  try {
    const c = JSON.parse(Buffer.from(parts[1]!, "base64url").toString("utf8")) as Partial<AccessClaims>;
    if (typeof c.sid !== "string" || typeof c.aid !== "string" || typeof c.exp !== "number") return null;
    return c.exp > nowSeconds ? { sid: c.sid, aid: c.aid, exp: c.exp } : null;
  } catch {
    return null;
  }
}

export function newRefreshToken(): { token: string; hash: Buffer } {
  const token = randomBytes(32).toString("base64url");
  return { token, hash: hashRefreshToken(token) };
}
export function hashRefreshToken(token: string): Buffer {
  return createHash("sha256").update(token).digest();
}
