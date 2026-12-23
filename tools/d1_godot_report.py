#!/usr/bin/env python3
"""Builds REPORT.md from the output of tools/d1_godot_journey.sh runs.
Usage: python3 tools/d1_godot_report.py <runs_dir> <out_md> [commit]
<runs_dir> holds runs/<label>/, negatives/<label>/ and switch/ with their <label>.jsonl, server_state.txt, run_info.txt, switch_results.txt."""
import glob, json, os, sys, collections

runs, out = sys.argv[1], sys.argv[2]
commit = sys.argv[3] if len(sys.argv) > 3 else "unrecorded"

def events(path):
    return [json.loads(l) for l in open(path) if l.strip()]

def first(d, pat):
    f = glob.glob(os.path.join(d, pat))
    return f[0] if f else None

L = []
L.append("# D1 Godot journey driver: results (real Godot client, real local server)\n")
L.append(f"Driver commit base: `{commit}`. Proof level: **scripted player in the real Godot client against the real server** (not the server-only bot, not a human playthrough). "
         "Linux, software GL. Server timing (movement rate, recovery timers) is real time; battle animations are shortened (speed scale 0.05).\n")
L.append("## Nine-step journeys\n")
L.append("| Run | Driver commit | Starter | Steps 1-9 | Warden attempts | Wild/NPC battles | Commands | Capsules thrown | Recoveries | Potions | Steps walked | Wall time | FAIL checks | Blocked |")
L.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
details = []
for d in sorted(glob.glob(os.path.join(runs, "runs", "j*"))):
    jf = first(d, "j*.jsonl")
    if not jf:
        continue
    ev = events(jf)
    start = next(e for e in ev if e["event"] == "start")
    end = next((e for e in ev if e["event"] == "end"), {})
    steps = {}
    for e in ev:
        if e["event"] == "step":
            steps[str(e["n"])] = e
    done = "".join(str(n) if str(n) in steps and steps[str(n)].get("result") == "pass" else "-" for n in range(1, 10))
    att = steps.get("9", {}).get("attempts", [])
    atts = ", ".join(f"{a['attempt']}:{a['outcome']}" for a in att) or "n/a"
    fails = [e for e in ev if e["event"] == "FAIL"]
    blocked = next((e for e in ev if e["event"] == "BLOCKED"), None)
    t = end.get("totals", {})
    ri = first(d, "run_info.txt")
    cm = next((w.split("=")[1] for w in open(ri).read().split() if w.startswith("commit=")), "?") if ri else "?"
    L.append(f"| {os.path.basename(d)} | `{cm}` | {start['starter']} | {done} | {atts} | {t.get('battles','?')} | {t.get('commands','?')} | {t.get('capsules','?')} | {t.get('recoveries','?')} | {t.get('potions','?')} | {t.get('steps','?')} | {end.get('wall_seconds','?')} s | {len(fails)} | {blocked['reason'] if blocked else '-'} |")
    passes = sum(1 for e in ev if e["event"] == "pass")
    details.append((os.path.basename(d), passes, fails, steps, jf, d))
L.append("\n`Steps 1-9` shows the step number when that step passed and `-` when it did not run or failed. Step list: 1 free starter and kit, 2 guided first encounter, 3 first six early encounters, "
         "4 two more Beasts captured, 5 demo taming and party, 6 team Level 7, 7 Tamer Center recovery (Healing Potion, Recover all), 8 Scout battle, 9 Warden win, gate open, Glimmer Hollow reached.\n")
for name, passes, fails, steps, jf, d in details:
    L.append(f"### {name}\n")
    L.append(f"- Checks passed: {passes}; FAIL lines: {len(fails)}")
    for f in fails:
        L.append(f"  - FAIL `{f['check']}`: {f.get('info','')}")
    s9 = steps.get("9", {})
    if s9:
        L.append(f"- Step 9: {s9.get('name')}; objective line at the end: \"{s9.get('objective','')}\"")
        for a in s9.get("attempts", []):
            L.append(f"  - Warden attempt {a['attempt']}: {a['outcome']} (front/mid/back {', '.join(a['formation'])})")
    st = os.path.join(d, "server_state.txt")
    if os.path.exists(st):
        L.append("- Server state after the run (database, compared with what the client showed):\n\n```\n" + open(st).read().strip() + "\n```")
    tl = first(d, "*_timelapse.mp4")
    if tl:
        L.append(f"- Recording: `{os.path.basename(tl)}` (time-lapse of the real viewport, one frame per 3 s of real time, played at 10 fps) and screenshots in `{os.path.basename(d)}_shots/`.")
    L.append("")

L.append("## Negative cases (Godot client, Warden fight with a seeded team)\n")
neg = collections.defaultdict(lambda: collections.Counter())
for f in glob.glob(os.path.join(runs, "negatives", "*", "*.jsonl")):
    for e in events(f):
        if e["event"] == "negative":
            neg[(e["case"], e["perm"] if e["case"] != "l10" else "-")][e["outcome"]] += 1
L.append("| Case | Formation order (species order, index) | Wins | Losses |")
L.append("|---|---|---|---|")
names = {"l10": "One L10 Beast", "l4": "Three L4 Beasts, default formation", "l5": "Three L5 Beasts"}
for (case, perm), c in sorted(neg.items()):
    L.append(f"| {names[case]} | {perm} | {c.get('victory',0)} | {c.get('defeat',0)} |")
L.append("\nThe samples are small by design (each Godot fight is a real client run); the large samples are the server matrix in `documentation/review/d1_server_evidence_2026_12_23/`. "
         "Formation index = permutation of the three Beasts sorted by species id: 0 = (01,02,03) default, 1 = (01,03,02), 2 = (02,01,03), 3 = (02,03,01), 4 = (03,01,02), 5 = (03,02,01).\n")

sw = os.path.join(runs, "switch", "switch_results.txt")
if os.path.exists(sw):
    L.append("## Demo switch off and production protection (real API)\n\n```\n" + open(sw).read().strip() + "\n```\n")
open(out, "w").write("\n".join(L) + "\n")
print("wrote", out)
