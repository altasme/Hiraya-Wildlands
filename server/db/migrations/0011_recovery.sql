-- 0011 Trainer Center recovery (ENG-017). GDD §9: Beasts do not heal by themselves; recovery takes real time (PROPOSED D-28).
-- One running recovery per Beast. Time is the database clock, never the device's. A due recovery is applied by
-- complete_due_recoveries(), which every reader calls first, so a Beast heals even if the player was offline.
CREATE TABLE recoveries (
  id           uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
  account_id   uuid        NOT NULL REFERENCES accounts (id) ON DELETE RESTRICT,
  beast_id     uuid        NOT NULL REFERENCES beasts (id) ON DELETE RESTRICT,
  status       text        NOT NULL DEFAULT 'running' CHECK (status IN ('running', 'done', 'cancelled')),
  hp_before    integer     NOT NULL CHECK (hp_before >= 0),
  target_hp    integer     NOT NULL CHECK (target_hp >= 1),   -- the Beast's max HP when the recovery started
  started_at   timestamptz NOT NULL DEFAULT now(),
  finish_at    timestamptz NOT NULL,
  completed_at timestamptz
);
CREATE UNIQUE INDEX recoveries_one_running ON recoveries (beast_id) WHERE status = 'running';
CREATE INDEX recoveries_account_idx ON recoveries (account_id, status);
GRANT SELECT, INSERT, UPDATE ON recoveries TO hiraya_app;

CREATE FUNCTION complete_due_recoveries(p_account uuid) RETURNS integer LANGUAGE plpgsql AS $$
DECLARE n integer;
BEGIN
  WITH due AS (
    UPDATE recoveries SET status = 'done', completed_at = now()
     WHERE account_id = p_account AND status = 'running' AND finish_at <= now()
     RETURNING beast_id, target_hp)
  UPDATE beasts b SET hp = GREATEST(b.hp, due.target_hp), version = b.version + 1
    FROM due WHERE b.id = due.beast_id AND b.state = 'tamed';
  GET DIAGNOSTICS n = ROW_COUNT;
  RETURN n;
END $$;
