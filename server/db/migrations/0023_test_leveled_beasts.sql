-- D-DES-097 (Director: "Approve steps 1-3"): a test-build-only tool can set the level of a Beast so testers can reach the level-10 signature moves.
-- Economy guard: a Beast set that way carries a PERMANENT `test_leveled` mark. It is never harvestable (levels 10 and 30 are harvest tiers) and the mark cannot be
-- cleared. The service layer refuses first; this trigger is the database-level guarantee, like 0017 for the starter and 0021 for the demo-tamed Beast.
ALTER TABLE beasts ADD COLUMN test_leveled boolean NOT NULL DEFAULT false;
CREATE FUNCTION beasts_protect_test_leveled() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF OLD.test_leveled AND NOT NEW.test_leveled THEN
    RAISE EXCEPTION 'the test-level mark of a Beast cannot be cleared' USING ERRCODE = 'check_violation';
  END IF;
  IF NEW.test_leveled AND NEW.state = 'harvested' THEN
    RAISE EXCEPTION 'a test-leveled Beast cannot be harvested' USING ERRCODE = 'check_violation';
  END IF;
  RETURN NEW;
END $$;
CREATE TRIGGER beasts_protect_test_leveled BEFORE UPDATE ON beasts FOR EACH ROW EXECUTE FUNCTION beasts_protect_test_leveled();
