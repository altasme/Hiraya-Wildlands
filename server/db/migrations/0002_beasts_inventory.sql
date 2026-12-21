-- 0002 beasts and inventory (ENG-004a). TECHNICAL_ARCHITECTURE §4.2; GDD §4.2 states, §6.
CREATE TABLE beasts (
  id            uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
  account_id    uuid        NOT NULL REFERENCES accounts (id) ON DELETE RESTRICT,
  species_id    text        NOT NULL,                       -- beast_... from data/beasts (checked by the API, data lives in files)
  state         text        NOT NULL CHECK (state IN ('captured', 'tamed', 'harvested')),
  level         integer     NOT NULL DEFAULT 1 CHECK (level >= 1),  -- the cap is data (Q-B4), not a DB rule
  exp           integer     NOT NULL DEFAULT 0 CHECK (exp >= 0),
  hp            integer     NOT NULL CHECK (hp >= 0),
  ap_max        integer     NOT NULL CHECK (ap_max >= 1),
  equipped_cards text[]     NOT NULL DEFAULT '{}',
  nickname      text,
  obtained_via  text        NOT NULL CHECK (obtained_via <> ''),  -- e.g. capture, starter
  created_at    timestamptz NOT NULL DEFAULT now(),
  version       integer     NOT NULL DEFAULT 1              -- optimistic lock for state changes
);
CREATE INDEX beasts_account_state_idx ON beasts (account_id, state);

CREATE TABLE inventory (
  account_id  uuid    NOT NULL REFERENCES accounts (id) ON DELETE RESTRICT,
  item_id     text    NOT NULL,                             -- item_... from data/items
  qty         bigint  NOT NULL CHECK (qty >= 0),
  PRIMARY KEY (account_id, item_id)
);
