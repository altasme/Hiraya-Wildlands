import { requireEnv, startHealthServer } from "../../health_server.ts";

startHealthServer("realtime", Number(process.env["PORT"] ?? 3001), requireEnv("DATABASE_URL"));
