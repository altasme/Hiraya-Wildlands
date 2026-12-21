-- 0006 battles (ENG-010a). TECHNICAL_ARCHITECTURE §5, DES CR-20: the server stores a snapshot (state + RNG positions + seq)
-- after every resolved action. `battle_log` is append-only: config + logged commands replay a battle exactly.
CREATE TABLE battles (
  id          uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
  account_id  uuid        NOT NULL REFERENCES accounts (id) ON DELETE RESTRICT,
  kind        text        NOT NULL CHECK (kind IN ('wild', 'npc', 'pvp')),
  status      text        NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'ended')),
  ai_profile  text        NOT NULL DEFAULT 'aggressive' CHECK (ai_profile IN ('aggressive', 'defensive', 'elemental')),
  config      jsonb       NOT NULL,                 -- BattleConfig: seed, both parties, formations
  state       jsonb       NOT NULL,                 -- BattleState snapshot after the last resolved action
  seq         integer     NOT NULL CHECK (seq >= 0),
  result      jsonb,                                -- BattleResult once ended
  created_at  timestamptz NOT NULL DEFAULT now(),
  updated_at  timestamptz NOT NULL DEFAULT now(),   -- last activity; wild battles idle > 10 min end as fled (CR-20)
  CHECK ((status = 'ended') = (result IS NOT NULL))
);
-- One live battle per account (a Tamer cannot fight two at once).
CREATE UNIQUE INDEX battles_one_active_idx ON battles (account_id) WHERE status = 'active';
CREATE INDEX battles_idle_idx ON battles (updated_at) WHERE status = 'active';

CREATE TABLE battle_log (
  id         bigserial   PRIMARY KEY,
  battle_id  uuid        NOT NULL REFERENCES battles (id) ON DELETE RESTRICT,
  seq        integer     NOT NULL,                  -- the state's seq the command was applied to
  actor      text        NOT NULL CHECK (actor IN ('player', 'ai', 'system')),
  command    jsonb       NOT NULL,                  -- the Command (or {"type":"timeout"} for a system end)
  events     jsonb       NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (battle_id, seq)
);

CREATE TRIGGER battle_log_append_only BEFORE UPDATE OR DELETE ON battle_log FOR EACH ROW EXECUTE FUNCTION ledger_forbid_mutation();
CREATE TRIGGER battle_log_no_truncate BEFORE TRUNCATE ON battle_log FOR EACH STATEMENT EXECUTE FUNCTION ledger_forbid_mutation();

GRANT SELECT, INSERT, UPDATE ON battles TO hiraya_app;
GRANT SELECT, INSERT ON battle_log TO hiraya_app;
GRANT USAGE, SELECT ON SEQUENCE battle_log_id_seq TO hiraya_app;
