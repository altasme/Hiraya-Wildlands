#!/usr/bin/env python3
"""Show what the checker newly flags in a sabotaged master vs its baseline (demonstration that it detects the planted faults). usage: compare_reports.py BASE_report.json BAD_report.json"""
import sys, json
a = json.load(open(sys.argv[1])); b = json.load(open(sys.argv[2]))
for k in b["checks"]:
    if k == "C1_luma_bands": continue
    ea = {json.dumps(e.get("tile") or [e.get("a"), e.get("b")]) for e in a["checks"][k].get("examples", [])}; full_b = b["checks"][k].get("examples", [])
    new = [e for e in full_b if json.dumps(e.get("tile") or [e.get("a"), e.get("b")]) not in ea]
    print(k, "baseline flagged", a["checks"][k].get("flagged", a["checks"][k].get("too_similar")), "sabotaged flagged", b["checks"][k].get("flagged", b["checks"][k].get("too_similar")), "new examples (first 10 listed in report):", new[:5])
