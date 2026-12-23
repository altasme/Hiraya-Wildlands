-- 0022 wild round cap (R-ENG-033, director F4 / D-DES-087, DES confirmations D-DES-091): a wild battle that reaches the round cap ends as a `draw`.
-- battle_settlements is append-only; only its outcome CHECK changes (the triggers are untouched). No other table gets a new value.
ALTER TABLE battle_settlements DROP CONSTRAINT battle_settlements_outcome_check;
ALTER TABLE battle_settlements ADD CONSTRAINT battle_settlements_outcome_check CHECK (outcome IN ('victory', 'defeat', 'fled', 'captured', 'draw'));
