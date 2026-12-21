-- 0013 battle setup phase (ENG, D-DES-035; formation_setup.md §2 "pre-battle confirmation"). A battle can wait in status 'setup' until the player
-- confirms the formation for it (then it becomes 'active' in ONE transaction that also validates and locks the formation), or cancels it.
-- A setup battle has no log, no result and no consequences, so cancelling simply deletes it (only 'setup' rows may ever be deleted).
ALTER TABLE battles DROP CONSTRAINT battles_status_check;
ALTER TABLE battles ADD CONSTRAINT battles_status_check CHECK (status IN ('setup', 'active', 'ended'));
DROP INDEX battles_one_active_idx;
CREATE UNIQUE INDEX battles_one_active_idx ON battles (account_id) WHERE status IN ('setup', 'active');
DROP INDEX battles_idle_idx;
CREATE INDEX battles_idle_idx ON battles (updated_at) WHERE status IN ('setup', 'active');

CREATE FUNCTION battles_forbid_delete_unless_setup() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF OLD.status <> 'setup' THEN RAISE EXCEPTION 'only a battle that has not started may be deleted'; END IF;
  RETURN OLD;
END $$;
CREATE TRIGGER battles_delete_setup_only BEFORE DELETE ON battles FOR EACH ROW EXECUTE FUNCTION battles_forbid_delete_unless_setup();
GRANT DELETE ON battles TO hiraya_app;
