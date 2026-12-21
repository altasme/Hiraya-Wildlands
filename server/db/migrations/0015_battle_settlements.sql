-- 0015 battle settlements (U1 review). One row per resolved battle, written in the same transaction as the resolution and
-- everything it settles (HP/EXP, capture Beast, NPC/POI state). The primary key on battle_id is the idempotency key:
-- the settlement hooks run only for the transaction that inserts the row, so no retry, reconnect or concurrent
-- duplicate can pay a battle twice. The stored `result` is what every retry gets back. Append-only.
CREATE TABLE battle_settlements (
  battle_id   uuid        PRIMARY KEY REFERENCES battles (id) ON DELETE RESTRICT,
  account_id  uuid        NOT NULL REFERENCES accounts (id) ON DELETE RESTRICT,
  outcome     text        NOT NULL CHECK (outcome IN ('victory', 'defeat', 'fled', 'captured')),
  result      jsonb       NOT NULL,
  settled_at  timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX battle_settlements_account_idx ON battle_settlements (account_id, settled_at);
CREATE TRIGGER battle_settlements_append_only BEFORE UPDATE OR DELETE ON battle_settlements FOR EACH ROW EXECUTE FUNCTION ledger_forbid_mutation();
CREATE TRIGGER battle_settlements_no_truncate BEFORE TRUNCATE ON battle_settlements FOR EACH STATEMENT EXECUTE FUNCTION ledger_forbid_mutation();
GRANT SELECT, INSERT ON battle_settlements TO hiraya_app;

-- Battles that ended before this migration were settled by the old path (once, under the row lock): record them as settled.
INSERT INTO battle_settlements (battle_id, account_id, outcome, result, settled_at)
  SELECT id, account_id, result->>'outcome', result, updated_at FROM battles WHERE status = 'ended' AND result IS NOT NULL;
