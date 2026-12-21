import { describe, expect, it } from "vitest";
import {
  RateLimiter, ValidationError, checkAppearance, checkPassword, checkTamerName, hashPassword, newRefreshToken, normalizeEmail,
  signAccessToken, verifyAccessToken, verifyPassword, hashRefreshToken,
} from "../src/index.ts";

const rules = { blockedTerms: ["badword"] };
const throwsCode = (fn: () => unknown, code: string) => { try { fn(); } catch (e) { expect((e as ValidationError).code).toBe(code); return; } throw new Error(`no error, wanted ${code}`); };

describe("passwords", () => {
  it("verifies the right password and rejects the wrong one", async () => {
    const h = await hashPassword("correct horse");
    expect(h).toMatch(/^argon2id\$m=19456,t=2,p=1\$/);
    expect(await verifyPassword("correct horse", h)).toBe(true);
    expect(await verifyPassword("correct horsf", h)).toBe(false);
  });
  it("salts every hash and rejects malformed stored values", async () => {
    expect(await hashPassword("same")).not.toBe(await hashPassword("same"));
    expect(await verifyPassword("x", "plaintext")).toBe(false);
  });
});

describe("access and refresh tokens", () => {
  const secret = "s".repeat(32);
  const claims = { sid: "s1", aid: "a1", exp: 2000 };
  it("round-trips and expires", () => {
    const t = signAccessToken(claims, secret);
    expect(verifyAccessToken(t, secret, 1999)).toEqual(claims);
    expect(verifyAccessToken(t, secret, 2000)).toBeNull();
  });
  it("rejects a forged signature, a different secret and tampered claims", () => {
    const t = signAccessToken(claims, secret);
    expect(verifyAccessToken(t, "x".repeat(32), 1)).toBeNull();
    const [v, , sig] = t.split(".");
    const forged = `${v}.${Buffer.from(JSON.stringify({ ...claims, aid: "admin" })).toString("base64url")}.${sig}`;
    expect(verifyAccessToken(forged, secret, 1)).toBeNull();
    expect(verifyAccessToken("garbage", secret, 1)).toBeNull();
  });
  it("refresh tokens are random and stored only as a hash", () => {
    const a = newRefreshToken();
    expect(a.token).not.toBe(newRefreshToken().token);
    expect(a.hash.equals(hashRefreshToken(a.token))).toBe(true);
    expect(a.hash.toString("base64url")).not.toContain(a.token);
  });
});

describe("validation", () => {
  it("normalizes emails and rejects bad ones", () => {
    expect(normalizeEmail("  Alta@Example.COM ")).toBe("alta@example.com");
    throwsCode(() => normalizeEmail("nope"), "invalid_email");
    throwsCode(() => normalizeEmail(`${"a".repeat(250)}@x.com`), "invalid_email");
  });
  it("enforces password length and not-the-email", () => {
    throwsCode(() => checkPassword("short", "a@b.co"), "password_too_short");
    throwsCode(() => checkPassword("x".repeat(129), "a@b.co"), "password_too_long");
    throwsCode(() => checkPassword("A@B.CO", "a@b.co"), "password_too_short");
    throwsCode(() => checkPassword("longer@b.co", "longer@b.co"), "password_is_email");
    expect(checkPassword("12345678", "a@b.co")).toBe("12345678");
  });
  it("accepts 3-16 character names of letters, digits and underscore", () => {
    expect(checkTamerName(" Alta_01 ", rules)).toBe("Alta_01");
    for (const n of ["ab", "a".repeat(17)]) throwsCode(() => checkTamerName(n, rules), "name_length");
    for (const n of ["bad name", "näme", "a-b-c"]) throwsCode(() => checkTamerName(n, rules), "name_characters");
    throwsCode(() => checkTamerName("12345", rules), "name_characters");
  });
  it("blocks listed terms even with letter swaps and separators", () => {
    for (const n of ["BadWord", "b4dw0rd", "xx_badword_xx", "b_a_d_w_o_r_d"]) throwsCode(() => checkTamerName(n, rules), "name_not_allowed");
    expect(checkTamerName("Goodname", rules)).toBe("Goodname");
  });
  const good = { body_type: "body_ph_01", skin_tone: "skin_ph_02", hair_style: "hair_ph_03", hair_color: "color_ph_04", outfit: "outfit_ph_01" };
  it("requires exactly the five appearance ids", () => {
    expect(checkAppearance(good)).toEqual(good);
    throwsCode(() => checkAppearance({ ...good, outfit: undefined }), "invalid_appearance");
    throwsCode(() => checkAppearance({ ...good, extra: "x" }), "invalid_appearance");
    throwsCode(() => checkAppearance({ ...good, hair_color: "Not An Id" }), "invalid_appearance");
    throwsCode(() => checkAppearance("x"), "invalid_appearance");
  });
  it("checks ids against the option lists once content provides them", () => {
    const allowed = { outfit: ["outfit_ph_01"], hair_style: ["hair_ph_09"] };
    throwsCode(() => checkAppearance(good, allowed), "invalid_appearance");
    expect(checkAppearance({ ...good, hair_style: "hair_ph_09" }, allowed).hair_style).toBe("hair_ph_09");
  });
});

describe("RateLimiter", () => {
  it("allows max attempts per window per key, then resets", () => {
    let t = 0;
    const l = new RateLimiter(3, 1000, () => t);
    expect([1, 2, 3, 4].map(() => l.allow("a"))).toEqual([true, true, true, false]);
    expect(l.allow("b")).toBe(true);
    t = 1000;
    expect(l.allow("a")).toBe(true);
  });
});
