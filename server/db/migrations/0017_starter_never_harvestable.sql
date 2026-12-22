-- Director decision 2026-12-22: the free starter Beast is PERMANENTLY ineligible for harvesting, whatever its level or the normal harvest rules.
-- Beasts acquired later (capture + taming) are unaffected. The service layer rejects the request first (`starter_not_harvestable`); these triggers are
-- the database-level guarantee, so no code path (a future endpoint, a script) can harvest a starter or relabel it to make it harvestable.
-- `obtained_via = 'starter'` is the existing marker that separates the starter from every other Beast (capture, ...).
CREATE FUNCTION beasts_protect_starter() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF OLD.obtained_via = 'starter' AND NEW.obtained_via IS DISTINCT FROM OLD.obtained_via THEN
    RAISE EXCEPTION 'a starter Beast cannot be relabelled' USING ERRCODE = 'check_violation';
  END IF;
  IF NEW.obtained_via = 'starter' AND NEW.state = 'harvested' THEN
    RAISE EXCEPTION 'a starter Beast cannot be harvested' USING ERRCODE = 'check_violation';
  END IF;
  RETURN NEW;
END $$;
CREATE TRIGGER beasts_protect_starter BEFORE UPDATE ON beasts FOR EACH ROW EXECUTE FUNCTION beasts_protect_starter();
