// Minimal HTTP service shell shared by the api and realtime stubs (ENG-004b).
// GET /health -> 200 {"status":"ok","db":"ok"} or 503 when the database is unreachable.
// Real endpoints arrive with ENG-006 (api) and the realtime milestone; this exists so compose,
// the reverse proxy and the deploy path can be exercised end to end.
import { createServer, type Server, type ServerResponse } from "node:http";
import pg from "pg";

export interface HealthServer { server: Server; stop(): Promise<void> }

export function startHealthServer(name: string, port: number, databaseUrl: string): HealthServer {
  const pool = new pg.Pool({ connectionString: databaseUrl, max: 2, connectionTimeoutMillis: 2000 });
  // An idle pooled connection dropped by the database must not crash the process.
  pool.on("error", (err) => console.error(`${name}: idle database client error: ${err.message}`));
  const server = createServer((req, res) => {
    if (req.method === "GET" && req.url === "/health") {
      pool.query("SELECT 1").then(
        () => reply(res, 200, { service: name, status: "ok", db: "ok" }),
        () => reply(res, 503, { service: name, status: "degraded", db: "unreachable" }),
      );
      return;
    }
    reply(res, 404, { error: "not_found" });
  });
  server.listen(port, process.env["BIND_HOST"] ?? "0.0.0.0", () =>   // BIND_HOST=127.0.0.1 for the local playtest package (D-ENG-071); default unchanged: containers need 0.0.0.0
     console.log(`${name}: listening on :${port}`));
  // Stop accepting requests, then wait for the pool to finish closing its connections.
  const stop = async (): Promise<void> => {
    await new Promise<void>((resolve) => server.close(() => resolve()));
    await pool.end();
  };
  const onSignal = () => void stop().then(() => process.exit(0));
  process.on("SIGTERM", onSignal);
  process.on("SIGINT", onSignal);
  return { server, stop };
}

function reply(res: ServerResponse, code: number, body: object): void {
  res.writeHead(code, { "content-type": "application/json" });
  res.end(JSON.stringify(body));
}

export function requireEnv(name: string): string {
  const v = process.env[name];
  if (!v) {
    console.error(`${name} is not set`);
    process.exit(1);
  }
  return v;
}
