-- 0020 the starter kit also comes with the FREE starter (director directive 2026-12-22, "Starter kit"; D-DES-044 contract, trigger amended per D-DES-062 ruling 9).
-- A grant row names what caused it: a fulfilled starter purchase (as before) or the free starter Beast. Exactly one source. Rows stay append-only and the key
-- (account_id, grant_id, item_id) still makes a replay add nothing. No backfill: existing rows and accounts are untouched.
ALTER TABLE item_grants ALTER COLUMN source_purchase_id DROP NOT NULL;
ALTER TABLE item_grants ADD COLUMN source_beast_id uuid REFERENCES beasts (id) ON DELETE RESTRICT;
ALTER TABLE item_grants ADD CONSTRAINT item_grants_one_source CHECK ((source_purchase_id IS NOT NULL) <> (source_beast_id IS NOT NULL));
CREATE INDEX item_grants_beast_idx ON item_grants (source_beast_id) WHERE source_beast_id IS NOT NULL;
