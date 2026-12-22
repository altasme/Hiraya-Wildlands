// D-ENG-067 (director decision, KI-ENG-060): the visitor address the rate limits count must not be forgeable.
import { describe, expect, it } from "vitest";
import { addressBucket, checkGuestEmail, clientAddress, ValidationError } from "../packages/accounts/src/index.ts";

describe("clientAddress", () => {
  it("believes only CF-Connecting-IP, and only behind a trusted proxy", () => {
    expect(clientAddress({ "cf-connecting-ip": "1.2.3.4", "x-forwarded-for": "6.6.6.6" }, "10.0.0.9", true)).toBe("1.2.3.4");
    expect(clientAddress({ "x-forwarded-for": "6.6.6.6, 7.7.7.7" }, "10.0.0.9", true)).toBe("10.0.0.9");      // never X-Forwarded-For
    expect(clientAddress({ "cf-connecting-ip": "1.2.3.4" }, "10.0.0.9", false)).toBe("10.0.0.9");           // not trusted: the socket address
    expect(clientAddress({}, undefined, false)).toBe("unknown");
    expect(clientAddress({ "cf-connecting-ip": "   " }, "10.0.0.9", true)).toBe("10.0.0.9");
    expect(clientAddress({ "cf-connecting-ip": "x".repeat(200) }, "10.0.0.9", true)).toBe("10.0.0.9");
  });
});

describe("addressBucket", () => {
  it("counts IPv6 by /64 and IPv4 as is", () => {
    expect(addressBucket("203.0.113.7")).toBe("203.0.113.7");
    expect(addressBucket("::ffff:203.0.113.7")).toBe("203.0.113.7");
    expect(addressBucket("2001:db8:1:2:aaaa:bbbb:cccc:dddd")).toBe("2001:0db8:0001:0002::/64");
    expect(addressBucket("2001:db8:1:2::1")).toBe("2001:0db8:0001:0002::/64");
    expect(addressBucket("2001:DB8:1:2:ffff:ffff:ffff:ffff")).toBe(addressBucket("2001:db8:1:2::9"));
    expect(addressBucket("2001:db8:1:3::1")).not.toBe(addressBucket("2001:db8:1:2::1"));
    expect(addressBucket("::1")).toBe("0000:0000:0000:0000::/64");
    expect(addressBucket("fe80::1%eth0")).toBe("fe80:0000:0000:0000::/64");
    expect(addressBucket("not an address")).toBe("not an address");
  });
});

describe("guest email domain", () => {
  it("is reserved for registrations that declare themselves guests", () => {
    expect(() => checkGuestEmail("someone@guest.hiraya.test", false)).toThrow(ValidationError);
    expect(() => checkGuestEmail("someone@example.com", true)).toThrow(ValidationError);
    expect(() => checkGuestEmail("guest-1@guest.hiraya.test", true)).not.toThrow();
    expect(() => checkGuestEmail("someone@example.com", false)).not.toThrow();
  });
});
