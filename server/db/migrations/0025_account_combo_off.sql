-- "Apply the combo test on all tester accounts" (Director): on the test server (env COMBO_DEFAULT=1) every account plays by the combo_p1 TEST rules unless it opted out.
-- combo_off records the opt-out (?combo=off). Default false. Never read unless the server test switch COMBO_DEFAULT is on; production has neither the switch nor the route.
ALTER TABLE accounts ADD COLUMN combo_off boolean NOT NULL DEFAULT false;
