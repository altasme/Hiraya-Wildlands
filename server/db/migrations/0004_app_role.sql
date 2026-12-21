-- 0004 privileges for the application role (ENG-004a). The API and realtime services connect as hiraya_app,
-- never as the owner that runs migrations. In compose the login role is created at database init
-- (server/db/init/01_app_role.sh); anywhere else this creates it without a login.
DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'hiraya_app') THEN
    CREATE ROLE hiraya_app NOLOGIN;
  END IF;
END $$;

GRANT USAGE ON SCHEMA public TO hiraya_app;

GRANT SELECT, INSERT, UPDATE, DELETE ON sessions, inventory TO hiraya_app;
GRANT SELECT, INSERT, UPDATE ON accounts, tamers, beasts, balances TO hiraya_app;  -- no DELETE: accounts, Tamers and Beasts are never removed

-- Ledgers: read and append only. Triggers in 0003 enforce this for every role; the grants make it explicit.
GRANT SELECT, INSERT ON ledger_txn, ledger_bc, ledger_be TO hiraya_app;
GRANT UPDATE (result) ON ledger_txn TO hiraya_app;
REVOKE UPDATE, DELETE, TRUNCATE ON ledger_bc, ledger_be FROM hiraya_app;
GRANT USAGE, SELECT ON SEQUENCE ledger_bc_id_seq, ledger_be_id_seq TO hiraya_app;
