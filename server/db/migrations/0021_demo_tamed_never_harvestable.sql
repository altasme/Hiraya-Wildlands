-- D-DES-080 (director, 2026-12-23): demo-only taming switch, Option B. A Beast tamed through the demo switch is labelled `obtained_via = 'capture_demo'`. It is
-- PERMANENTLY ineligible for harvesting (a free taming must never become a Beast Energy reward) and cannot be relabelled to become harvestable.
-- The service layer refuses first (`demo_tamed_not_harvestable`); this trigger is the database-level guarantee, like 0017 for the starter.
CREATE FUNCTION beasts_protect_demo_tamed() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF OLD.obtained_via = 'capture_demo' AND NEW.obtained_via IS DISTINCT FROM OLD.obtained_via THEN
    RAISE EXCEPTION 'a demo-tamed Beast cannot be relabelled' USING ERRCODE = 'check_violation';
  END IF;
  IF NEW.obtained_via = 'capture_demo' AND NEW.state = 'harvested' THEN
    RAISE EXCEPTION 'a demo-tamed Beast cannot be harvested' USING ERRCODE = 'check_violation';
  END IF;
  RETURN NEW;
END $$;
CREATE TRIGGER beasts_protect_demo_tamed BEFORE UPDATE ON beasts FOR EACH ROW EXECUTE FUNCTION beasts_protect_demo_tamed();
