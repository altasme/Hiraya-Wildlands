-- 0010 harvest records (ENG-016). GDD §6.5: in one database transaction the server verifies ownership, state and eligibility,
-- sets the Beast `harvested`, writes a harvest record and a BE ledger credit that references it. The record is append-only.
CREATE TABLE harvests (
  id                      uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
  account_id              uuid        NOT NULL REFERENCES accounts (id) ON DELETE RESTRICT,
  beast_id                uuid        NOT NULL UNIQUE REFERENCES beasts (id) ON DELETE RESTRICT,   -- a Beast can be harvested once
  species_id              text        NOT NULL,
  rarity                  text        NOT NULL,
  level                   integer     NOT NULL CHECK (level >= 1),
  tier                    integer     NOT NULL CHECK (tier >= 1),
  be_micro                bigint      NOT NULL CHECK (be_micro > 0),
  php_reference_centavos  bigint      NOT NULL CHECK (php_reference_centavos >= 0),   -- reference value only, never a payout (CA)
  txn_id                  uuid        NOT NULL REFERENCES ledger_txn (id) ON DELETE RESTRICT,
  created_at              timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX harvests_account_idx ON harvests (account_id, created_at);
CREATE TRIGGER harvests_append_only BEFORE UPDATE OR DELETE ON harvests FOR EACH ROW EXECUTE FUNCTION ledger_forbid_mutation();
CREATE TRIGGER harvests_no_truncate BEFORE TRUNCATE ON harvests FOR EACH STATEMENT EXECUTE FUNCTION ledger_forbid_mutation();
GRANT SELECT, INSERT ON harvests TO hiraya_app;
