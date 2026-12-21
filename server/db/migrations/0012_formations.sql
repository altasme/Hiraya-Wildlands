-- 0012 saved formations (ENG, D-DES-035; documentation/design/ux/formation_setup.md §5).
-- One row per account: which party Beast stands in each position and the ordered reserve. `positions` is a JSON object keyed by position id
-- (VS-1: front, mid, back; the ids are data so later stages can add positions without a schema change). Beast ids are checked by the
-- server at save and again at battle start; a battle copies the formation into its own config, so combat never changes this row.
CREATE TABLE formations (
  account_id uuid        PRIMARY KEY REFERENCES accounts (id) ON DELETE RESTRICT,
  positions  jsonb       NOT NULL CHECK (jsonb_typeof(positions) = 'object'),
  reserve    jsonb       NOT NULL DEFAULT '[]' CHECK (jsonb_typeof(reserve) = 'array'),
  version    integer     NOT NULL DEFAULT 1 CHECK (version >= 1),
  updated_at timestamptz NOT NULL DEFAULT now()
);
GRANT SELECT, INSERT, UPDATE ON formations TO hiraya_app;
