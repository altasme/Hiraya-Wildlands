-- 0014 encounter persistence (ENG, U1 / D-DES-037; formation_setup.md §9). A wild habitat encounter is stored ONCE, when the encounter check
-- succeeds: species, level, number of Beasts and the battle RNG seed live in `config`. Cancelling the confirmation only moves `phase` back to
-- 'pending'; nothing is rolled again. The battle row id is the stable encounter id.
--   status 'setup'  = encounter exists, battle not started.   phase 'pending' = shown / cancelled, 'setup' = confirmation open.
--   status 'expired' = resolved without rewards, EXP or defeat (PROPOSED expiry rules, formation_setup.md §9.5); kept for the audit trail.
ALTER TABLE battles DROP CONSTRAINT battles_status_check;
ALTER TABLE battles ADD CONSTRAINT battles_status_check CHECK (status IN ('setup', 'active', 'ended', 'expired'));
ALTER TABLE battles ADD COLUMN phase text CHECK (phase IN ('pending', 'setup'));
ALTER TABLE battles ADD COLUMN habitat text;            -- the habitat zone a wild encounter was created in (expiry rule 5a)
ALTER TABLE battles ADD CONSTRAINT battles_phase_only_in_setup CHECK ((status = 'setup') = (phase IS NOT NULL));
-- existing 'setup' rows (none in production) are open confirmations
