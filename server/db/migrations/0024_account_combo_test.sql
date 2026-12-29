-- "Test P1 combos" (Director): an opt-in TEST flag per account. Default false for everyone. It is set only through POST /test/combo, which exists only when the server test-tools switch
-- is on (never in production). A flagged account's NEW wild/NPC battles use the combo_p1 rules; the rules are then fixed inside that battle. Nothing else reads or changes it.
ALTER TABLE accounts ADD COLUMN combo_test boolean NOT NULL DEFAULT false;
