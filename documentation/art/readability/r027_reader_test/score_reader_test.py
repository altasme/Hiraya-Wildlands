#!/usr/bin/env python3
"""Scores r027 reader test answers. Usage: score_reader_test.py [answer_sheet.csv] (default: answer_sheet.csv next to this file).
Rule (DES proposal, unvalidated): the Mudhorn/Scalewall pair passes when NO tester confuses the two in either condition (3 of 3 testers). Prints a confusion table and writes reader_test_results.json.
Refuses to score blank sheets so nothing can be reported as a result before testers have answered."""
import csv, json, os, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__)); path = sys.argv[1] if len(sys.argv) > 1 else f"{HERE}/answer_sheet.csv"
key = json.load(open(f"{HERE}/ANSWER_KEY_do_not_show_testers.json")); rows = list(csv.DictReader(open(path)))
norm = lambda s: s.strip().lower().replace("beast_ph_", "")
if not any(r["named_species"].strip() for r in rows): sys.exit("NO RESULTS: answer sheet is blank (reader test not conducted).")
conf = collections.defaultdict(collections.Counter); per = {}; pair_fail = []
for r in rows:
    t, c, n = r["tester"], r["condition"], r["position"]; truth = key[t][c][n]; ans = r["named_species"].strip()
    if not ans: continue
    ok = norm(ans) == norm(truth); conf[truth][ans.title()] += 1; per.setdefault((t, c), []).append(ok)
    if {truth, ans.title()} == {"Mudhorn", "Scalewall"}: pair_fail.append((t, c, n, truth, ans.title()))
out = {"per_tester_condition_accuracy": {f"{t}/{c}": f"{sum(v)}/{len(v)}" for (t, c), v in per.items()}, "mudhorn_scalewall_confusions": pair_fail, "confusion": {k: dict(v) for k, v in conf.items()},
       "answered_sheets": len(per), "pair_rule_met": (len(pair_fail) == 0 and len(per) == 6)}
json.dump(out, open(f"{HERE}/reader_test_results.json", "w"), indent=1); print(json.dumps(out, indent=1))
if len(per) != 6: print("INCOMPLETE: need 3 testers x 2 conditions (6 sheets).")
