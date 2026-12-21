-- 0007 overworld state (ENG-013b). TECHNICAL_ARCHITECTURE §6.
-- `tamer_world` holds what the encounter manager needs between steps: the persisted `encounter` RNG stream (so a reconnect
-- cannot re-roll an encounter), the pity counter and the quiet-period step counter (GDD §5.1). The Tamer's position stays on `tamers`.
-- `world_flags` records one-off world facts per account (NPC defeated, gate opened, POI used); ENG-014 sets them.
CREATE TABLE tamer_world (
  account_id         uuid        PRIMARY KEY REFERENCES accounts (id) ON DELETE RESTRICT,
  encounter_rng      jsonb       NOT NULL,                       -- RngState: the four uint32 words of each named stream
  pity               integer     NOT NULL DEFAULT 0 CHECK (pity >= 0),
  steps_since_battle integer     NOT NULL DEFAULT 0 CHECK (steps_since_battle >= 0),
  battle_seen_at     timestamptz,                                 -- newest ended battle already counted (restarts the quiet period)
  updated_at         timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE world_flags (
  account_id uuid        NOT NULL REFERENCES accounts (id) ON DELETE RESTRICT,
  key        text        NOT NULL CHECK (key ~ '^flag_[a-z0-9]+(_[a-z0-9]+)*$'),
  set_at     timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (account_id, key)
);

GRANT SELECT, INSERT, UPDATE ON tamer_world TO hiraya_app;
GRANT SELECT, INSERT ON world_flags TO hiraya_app;   -- flags are only ever set
