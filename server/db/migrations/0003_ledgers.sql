-- 0003 append-only ledgers and the balances cache (ENG-004a). TECHNICAL_ARCHITECTURE §4.2, §8; D-ENG-006.
-- BC = integer BC. BE = integer micro-BE (1 BE = 1,000,000). Both are bigint and never fractional (D-30).
--
-- Idempotency: one ledger_txn row per business action, unique on (account_id, idem_key). Every entry of the
-- action carries txn_id + entry_no, unique per txn. A retry hits ledger_txn's unique index and returns the
-- stored result; one action can write any number of entries.
-- ledger_txn.account_id is the ACTOR (the key's scope). Entries carry their own account_id because one action
-- may credit other accounts (e.g. referral commissions on a purchase).

CREATE TABLE ledger_txn (
  id           uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
  account_id   uuid        NOT NULL REFERENCES accounts (id) ON DELETE RESTRICT,
  action       text        NOT NULL CHECK (action <> ''),
  idem_key     uuid        NOT NULL,
  request_hash bytea       NOT NULL,   -- hash of the action and its server-resolved parameters; a reused key with another hash is rejected
  result       jsonb,                  -- stored once, when the action completes
  created_at   timestamptz NOT NULL DEFAULT now(),
  UNIQUE (account_id, idem_key)
);

CREATE TABLE ledger_bc (
  id          bigserial   PRIMARY KEY,
  txn_id      uuid        NOT NULL REFERENCES ledger_txn (id) ON DELETE RESTRICT,
  entry_no    smallint    NOT NULL CHECK (entry_no >= 1),
  account_id  uuid        NOT NULL REFERENCES accounts (id) ON DELETE RESTRICT,
  amount      bigint      NOT NULL CHECK (amount <> 0),   -- credit > 0, debit < 0
  reason      text        NOT NULL CHECK (reason <> ''),
  source_type text        NOT NULL CHECK (source_type <> ''),
  source_id   text        NOT NULL CHECK (source_id <> ''),
  created_at  timestamptz NOT NULL DEFAULT now(),
  UNIQUE (txn_id, entry_no)
);
CREATE INDEX ledger_bc_account_idx ON ledger_bc (account_id, id);

CREATE TABLE ledger_be (
  id           bigserial   PRIMARY KEY,
  txn_id       uuid        NOT NULL REFERENCES ledger_txn (id) ON DELETE RESTRICT,
  entry_no     smallint    NOT NULL CHECK (entry_no >= 1),
  account_id   uuid        NOT NULL REFERENCES accounts (id) ON DELETE RESTRICT,
  amount_micro bigint      NOT NULL CHECK (amount_micro <> 0),
  kind         text        NOT NULL CHECK (kind IN ('available', 'hold')),
  reason       text        NOT NULL CHECK (reason <> ''),
  source_type  text        NOT NULL CHECK (source_type <> ''),
  source_id    text        NOT NULL CHECK (source_id <> ''),
  created_at   timestamptz NOT NULL DEFAULT now(),
  UNIQUE (txn_id, entry_no)
);
CREATE INDEX ledger_be_account_idx ON ledger_be (account_id, id);

-- Cache of SUM(ledger). Reconciled nightly (ENG-005). Never negative.
CREATE TABLE balances (
  account_id         uuid        PRIMARY KEY REFERENCES accounts (id) ON DELETE RESTRICT,
  bc                 bigint      NOT NULL DEFAULT 0 CHECK (bc >= 0),
  be_available_micro bigint      NOT NULL DEFAULT 0 CHECK (be_available_micro >= 0),
  be_hold_micro      bigint      NOT NULL DEFAULT 0 CHECK (be_hold_micro >= 0),
  version            integer     NOT NULL DEFAULT 0,
  updated_at         timestamptz NOT NULL DEFAULT now()
);

-- Every account has a balances row, so the money code can always SELECT ... FOR UPDATE it.
CREATE FUNCTION create_balances_row() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  INSERT INTO balances (account_id) VALUES (NEW.id);
  RETURN NEW;
END $$;
CREATE TRIGGER accounts_create_balances AFTER INSERT ON accounts
  FOR EACH ROW EXECUTE FUNCTION create_balances_row();

-- Append-only, enforced in the database for every role including the owner (corrections are new entries).
CREATE FUNCTION ledger_forbid_mutation() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  RAISE EXCEPTION '% on % is not allowed: ledger tables are append-only; write a correcting entry instead', TG_OP, TG_TABLE_NAME
    USING ERRCODE = 'insufficient_privilege';
END $$;

CREATE TRIGGER ledger_bc_append_only BEFORE UPDATE OR DELETE ON ledger_bc FOR EACH ROW EXECUTE FUNCTION ledger_forbid_mutation();
CREATE TRIGGER ledger_bc_no_truncate BEFORE TRUNCATE ON ledger_bc FOR EACH STATEMENT EXECUTE FUNCTION ledger_forbid_mutation();
CREATE TRIGGER ledger_be_append_only BEFORE UPDATE OR DELETE ON ledger_be FOR EACH ROW EXECUTE FUNCTION ledger_forbid_mutation();
CREATE TRIGGER ledger_be_no_truncate BEFORE TRUNCATE ON ledger_be FOR EACH STATEMENT EXECUTE FUNCTION ledger_forbid_mutation();
CREATE TRIGGER ledger_txn_no_delete BEFORE DELETE ON ledger_txn FOR EACH ROW EXECUTE FUNCTION ledger_forbid_mutation();
CREATE TRIGGER ledger_txn_no_truncate BEFORE TRUNCATE ON ledger_txn FOR EACH STATEMENT EXECUTE FUNCTION ledger_forbid_mutation();

-- ledger_txn is the one exception: `result` may be set exactly once (NULL -> value); nothing else may change.
CREATE FUNCTION ledger_txn_set_result_once() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF OLD.result IS NULL AND NEW.result IS NOT NULL
     AND (NEW.id, NEW.account_id, NEW.action, NEW.idem_key, NEW.request_hash, NEW.created_at)
         IS NOT DISTINCT FROM (OLD.id, OLD.account_id, OLD.action, OLD.idem_key, OLD.request_hash, OLD.created_at) THEN
    RETURN NEW;
  END IF;
  RAISE EXCEPTION 'UPDATE on ledger_txn is not allowed except setting result once' USING ERRCODE = 'insufficient_privilege';
END $$;
CREATE TRIGGER ledger_txn_result_once BEFORE UPDATE ON ledger_txn FOR EACH ROW EXECUTE FUNCTION ledger_txn_set_result_once();
