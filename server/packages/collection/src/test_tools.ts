// Test-build-only tools switch (D-DES-097 step 3: the set-level tool). SERVER-controlled, OFF by default, impossible in production.
// Same fail-closed rule as the demo taming switch: it can only be requested with TEST_TOOLS=1 AND an explicit non-production environment name; anything else
// (unset, "production", "staging", a typo) refuses to start the server rather than silently running with the tools on. NODE_ENV=production always refuses.

export const TEST_TOOLS_ENVIRONMENTS = ["local", "demo", "test"] as const;

export class TestToolsConfigError extends Error {}

export interface TestToolsConfig { enabled: boolean }

export function resolveTestTools(env: Record<string, string | undefined>): TestToolsConfig {
  const asked = env["TEST_TOOLS"];
  if (asked === undefined || asked === "" || asked === "0") return { enabled: false };
  if (asked !== "1") throw new TestToolsConfigError(`TEST_TOOLS must be 1 or 0, got "${asked}"`);
  if (env["NODE_ENV"] === "production") throw new TestToolsConfigError("TEST_TOOLS=1 is refused when NODE_ENV=production");
  const name = env["HIRAYA_ENV"];
  if (!name || !(TEST_TOOLS_ENVIRONMENTS as readonly string[]).includes(name)) {
    throw new TestToolsConfigError(`TEST_TOOLS=1 needs HIRAYA_ENV to be one of ${TEST_TOOLS_ENVIRONMENTS.join(", ")} (got "${name ?? ""}"): it is never allowed in production`);
  }
  return { enabled: true };
}
