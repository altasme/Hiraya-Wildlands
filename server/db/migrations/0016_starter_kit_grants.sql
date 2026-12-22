-- 0016 starter kit grants (D-DES-044, starter_kit_spec.md C3-C6, C9). One row per item per grant, written in the SAME transaction that
-- fulfils the starter Beast purchase and adds the items to `inventory`. The primary key (account_id, grant_id, item_id) is the duplicate
-- protection: the inventory is only changed for the transaction that newly inserts the row, so no retry, repeated callback, reconnect or
-- login can grant twice. Append-only (no UPDATE, DELETE or TRUNCATE). No ledger entry: items are not money. NO backfill (director,
-- 2026-12-22): accounts whose starter purchase was fulfilled before this migration get no rows and no kit.
CREATE TABLE item_grants (
  account_id          uuid        NOT NULL REFERENCES accounts (id) ON DELETE RESTRICT,
  grant_id            text        NOT NULL,
  item_id             text        NOT NULL,
  qty                 integer     NOT NULL CHECK (qty > 0),
  source_purchase_id  uuid        NOT NULL REFERENCES purchases (id) ON DELETE RESTRICT,
  created_at          timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (account_id, grant_id, item_id)
);
CREATE INDEX item_grants_purchase_idx ON item_grants (source_purchase_id);
CREATE TRIGGER item_grants_append_only BEFORE UPDATE OR DELETE ON item_grants FOR EACH ROW EXECUTE FUNCTION ledger_forbid_mutation();
CREATE TRIGGER item_grants_no_truncate BEFORE TRUNCATE ON item_grants FOR EACH STATEMENT EXECUTE FUNCTION ledger_forbid_mutation();
GRANT SELECT, INSERT ON item_grants TO hiraya_app;
