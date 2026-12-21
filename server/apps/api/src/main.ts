import { requireEnv, startHealthServer } from "../../health_server.ts";

startHealthServer("api", Number(process.env["PORT"] ?? 3000), requireEnv("DATABASE_URL"));
