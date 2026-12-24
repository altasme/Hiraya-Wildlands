// Guest registration switch (director decision 2026-12-24, S-2). SERVER-controlled, OFF by default, impossible in production.
// Same fail-closed pattern as the demo-taming switch (packages/collection/src/demo_taming.ts): it can only be requested with GUEST_REGISTRATION=1 AND an explicit
// non-production environment name; anything else (a typo, "production", "staging", HIRAYA_ENV unset) refuses to start the server instead of silently allowing guests.
// NODE_ENV=production always refuses. Normal registration (email + password) is not affected by this switch.

export const GUEST_REGISTRATION_ENVIRONMENTS = ["local", "demo", "test"] as const;

export class GuestRegistrationConfigError extends Error {}

export interface GuestRegistrationConfig { enabled: boolean }

export function resolveGuestRegistration(env: Record<string, string | undefined>): GuestRegistrationConfig {
  const asked = env["GUEST_REGISTRATION"];
  if (asked === undefined || asked === "" || asked === "0") return { enabled: false };
  if (asked !== "1") throw new GuestRegistrationConfigError(`GUEST_REGISTRATION must be 1 or 0, got "${asked}"`);
  if (env["NODE_ENV"] === "production") throw new GuestRegistrationConfigError("GUEST_REGISTRATION=1 is refused when NODE_ENV=production");
  const name = env["HIRAYA_ENV"];
  if (!name || !(GUEST_REGISTRATION_ENVIRONMENTS as readonly string[]).includes(name)) {
    throw new GuestRegistrationConfigError(`GUEST_REGISTRATION=1 needs HIRAYA_ENV to be one of ${GUEST_REGISTRATION_ENVIRONMENTS.join(", ")} (got "${name ?? ""}"): guest accounts are never allowed in production`);
  }
  return { enabled: true };
}
