// Demo-only taming switch (director D-DES-080, 2026-12-23, Option B; R-ENG-023). SERVER-controlled, OFF by default, impossible in production.
// It does NOT decide the permanent taming economy (PHP / BC / price stay undecided; the purchase path in packages/payments is untouched).
// Fail-closed: the switch can only be requested with DEMO_TAMING=1 AND an explicit non-production environment name; anything else (unset, "production",
// "staging", a typo) refuses to start the server rather than silently running with the switch on. NODE_ENV=production always refuses.

export const DEMO_TAMING_ENVIRONMENTS = ["local", "demo", "test"] as const;

export class DemoTamingConfigError extends Error {}

export interface DemoTamingConfig { enabled: boolean }

export function resolveDemoTaming(env: Record<string, string | undefined>): DemoTamingConfig {
  const asked = env["DEMO_TAMING"];
  if (asked === undefined || asked === "" || asked === "0") return { enabled: false };
  if (asked !== "1") throw new DemoTamingConfigError(`DEMO_TAMING must be 1 or 0, got "${asked}"`);
  if (env["NODE_ENV"] === "production") throw new DemoTamingConfigError("DEMO_TAMING=1 is refused when NODE_ENV=production");
  const name = env["HIRAYA_ENV"];
  if (!name || !(DEMO_TAMING_ENVIRONMENTS as readonly string[]).includes(name)) {
    throw new DemoTamingConfigError(`DEMO_TAMING=1 needs HIRAYA_ENV to be one of ${DEMO_TAMING_ENVIRONMENTS.join(", ")} (got "${name ?? ""}"): it is never allowed in production`);
  }
  return { enabled: true };
}
