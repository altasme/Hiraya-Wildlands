import type { AddressInfo } from "node:net";
import { expect, it } from "vitest";
import { startHealthServer } from "../apps/health_server.ts";
import { describeDb, useTestDb } from "./db_helper.ts";

async function get(url: string, path: string, name = "t"): Promise<{ status: number; body: unknown }> {
  const { server, stop } = startHealthServer(name, 0, url);
  await new Promise((r) => server.once("listening", r));
  try {
    const res = await fetch(`http://127.0.0.1:${(server.address() as AddressInfo).port}${path}`);
    return { status: res.status, body: await res.json() };
  } finally {
    await stop();
  }
}

describeDb("health server (compose stub)", () => {
  const db = useTestDb();

  it("reports ok when the database answers", async () => {
    expect(await get(db().url, "/health")).toEqual({ status: 200, body: { service: "t", status: "ok", db: "ok" } });
  });

  it("reports 503 when the database is unreachable", async () => {
    const r = await get("postgres://nobody:x@127.0.0.1:1/none", "/health");
    expect(r.status).toBe(503);
    expect(r.body).toMatchObject({ status: "degraded", db: "unreachable" });
  });

  it("returns 404 for unknown paths", async () => {
    expect((await get(db().url, "/nope")).status).toBe(404);
  });
});
