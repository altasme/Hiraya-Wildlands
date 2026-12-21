-- 0008 NPC Tamers and discovery points (ENG-014). GDD §5.3, §5.4.
-- `battles.context` says why a battle exists ({"npc": id} or {"poi": id}); when it ends, the world rules read it (defeat flags, rematch time).
ALTER TABLE battles ADD COLUMN context jsonb;

-- One row per Tamer and NPC Tamer: when first and last defeated (rematch after a cooldown, or never for challengers).
CREATE TABLE npc_state (
  account_id          uuid        NOT NULL REFERENCES accounts (id) ON DELETE RESTRICT,
  npc_id              text        NOT NULL,
  defeats             integer     NOT NULL DEFAULT 0 CHECK (defeats >= 0),
  first_defeated_at   timestamptz,
  last_defeated_at    timestamptz,
  PRIMARY KEY (account_id, npc_id)
);

-- One row per Tamer and discovery point: when it was last used up.
CREATE TABLE poi_state (
  account_id   uuid        NOT NULL REFERENCES accounts (id) ON DELETE RESTRICT,
  poi_id       text        NOT NULL,
  uses         integer     NOT NULL DEFAULT 0 CHECK (uses >= 0),
  last_used_at timestamptz,
  PRIMARY KEY (account_id, poi_id)
);

GRANT SELECT, INSERT, UPDATE ON npc_state, poi_state TO hiraya_app;
