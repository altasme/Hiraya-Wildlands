// Nightly job entry point (ENG-005): DATABASE_URL=... node server/packages/ledger/src/reconcile_cli.ts
// Exit 0 = ledgers and balances agree; exit 1 = mismatch (the report is printed as JSON); exit 2 = could not run.
// TODO(ENG later): also write mismatches to audit_log and alert; that table does not exist yet.
import pg from "pg";
import { reconcile } from "./reconcile.ts";

const url = process.env["DATABASE_URL"];
if (!url) {
  console.error("reconcile: DATABASE_URL is not set");
  process.exit(2);
}
const client = new pg.Client({ connectionString: url });
try {
  await client.connect();
  const report = await reconcile(client);
  console.log(JSON.stringify(report));
  process.exitCode = report.ok ? 0 : 1;
} catch (err) {
  console.error(`reconcile: ${(err as Error).message}`);
  process.exitCode = 2;
} finally {
  await client.end().catch(() => undefined);
}
